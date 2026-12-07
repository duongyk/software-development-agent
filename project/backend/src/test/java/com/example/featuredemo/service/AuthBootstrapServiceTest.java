package com.example.featuredemo.service;

import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.example.featuredemo.repository.AuthAccountRepository;
import jakarta.validation.Validation;
import jakarta.validation.Validator;
import jakarta.validation.ValidatorFactory;
import java.time.Instant;
import java.util.UUID;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.boot.DefaultApplicationArguments;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;

@ExtendWith(MockitoExtension.class)
class AuthBootstrapServiceTest {

	@Mock
	private AuthAccountRepository accountRepository;

	private ValidatorFactory validatorFactory;
	private Validator validator;

	@BeforeEach
	void setUp() {
		validatorFactory = Validation.buildDefaultValidatorFactory();
		validator = validatorFactory.getValidator();
	}

	@AfterEach
	void tearDown() {
		validatorFactory.close();
	}

	@Test
	void run_insertsNormalizedAdminWithConfiguredBcryptHash() {
		String passwordHash = new BCryptPasswordEncoder().encode("test-only password");
		AuthBootstrapService bootstrapService = new AuthBootstrapService(
				accountRepository,
				validator,
				" ADMIN@EXAMPLE.COM ",
				passwordHash
		);
		when(accountRepository.insertAdminIfAbsent(any(UUID.class), eq("admin@example.com"), eq(passwordHash), any(Instant.class)))
				.thenReturn(1);

		bootstrapService.run(new DefaultApplicationArguments(new String[0]));

		verify(accountRepository).insertAdminIfAbsent(
				any(UUID.class),
				eq("admin@example.com"),
				eq(passwordHash),
				any(Instant.class)
		);
	}

	@Test
	void run_skipsBootstrapWhenBothValuesAreAbsent() {
		AuthBootstrapService bootstrapService = new AuthBootstrapService(accountRepository, validator, "", "");

		bootstrapService.run(new DefaultApplicationArguments(new String[0]));

		verify(accountRepository, never()).insertAdminIfAbsent(
				any(UUID.class),
				any(String.class),
				any(String.class),
				any(Instant.class)
		);
	}

	@Test
	void run_rejectsPartialOrInvalidBootstrapConfigurationWithoutWriting() {
		AuthBootstrapService partialConfiguration = new AuthBootstrapService(
				accountRepository,
				validator,
				"admin@example.com",
				""
		);
		AuthBootstrapService invalidHash = new AuthBootstrapService(
				accountRepository,
				validator,
				"admin@example.com",
				"not-a-hash"
		);

		assertThrows(
				IllegalStateException.class,
				() -> partialConfiguration.run(new DefaultApplicationArguments(new String[0]))
		);
		assertThrows(
				IllegalStateException.class,
				() -> invalidHash.run(new DefaultApplicationArguments(new String[0]))
		);
		verify(accountRepository, never()).insertAdminIfAbsent(
				any(UUID.class),
				any(String.class),
				any(String.class),
				any(Instant.class)
		);
	}
}