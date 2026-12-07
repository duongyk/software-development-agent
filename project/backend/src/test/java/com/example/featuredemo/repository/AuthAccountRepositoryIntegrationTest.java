package com.example.featuredemo.repository;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.example.featuredemo.entity.AuthAccount;
import com.example.featuredemo.entity.AuthRole;
import com.example.featuredemo.service.AuthBootstrapService;
import jakarta.validation.Validator;
import java.sql.Timestamp;
import java.time.Instant;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.DefaultApplicationArguments;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;

@SpringBootTest
@ActiveProfiles("test")
@Testcontainers(disabledWithoutDocker = true)
class AuthAccountRepositoryIntegrationTest {

	private static final PostgreSQLContainer<?> POSTGRES = new PostgreSQLContainer<>("postgres:16-alpine");

	@Container
	private static final PostgreSQLContainer<?> POSTGRES_CONTAINER = POSTGRES;

	private final AuthAccountRepository accountRepository;
	private final JdbcTemplate jdbcTemplate;
	private final PasswordEncoder passwordEncoder;
	private final Validator validator;

	@Autowired
	AuthAccountRepositoryIntegrationTest(
			AuthAccountRepository accountRepository,
			JdbcTemplate jdbcTemplate,
			PasswordEncoder passwordEncoder,
			Validator validator
	) {
		this.accountRepository = accountRepository;
		this.jdbcTemplate = jdbcTemplate;
		this.passwordEncoder = passwordEncoder;
		this.validator = validator;
	}

	@DynamicPropertySource
	static void configureDatabase(DynamicPropertyRegistry registry) {
		registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
		registry.add("spring.datasource.username", POSTGRES::getUsername);
		registry.add("spring.datasource.password", POSTGRES::getPassword);
	}

	@BeforeEach
	void cleanDatabase() {
		accountRepository.deleteAll();
	}

	@Test
	void saveAndFindByEmail_persistsAccountWithoutChangingProfileTable() {
		AuthAccount account = createAccount("admin@example.com", AuthRole.ADMIN, passwordEncoder.encode("test-only"));

		accountRepository.saveAndFlush(account);

		AuthAccount found = accountRepository.findByEmail("admin@example.com").orElseThrow();
		assertEquals(account.getId(), found.getId());
		assertEquals("admin@example.com", found.getEmail());
		assertEquals(AuthRole.ADMIN, found.getRole());
		assertEquals(account.getPasswordHash(), found.getPasswordHash());
	}

	@Test
	void saveAndFlush_rejectsDuplicateEmail() {
		accountRepository.saveAndFlush(createAccount(
				"admin@example.com",
				AuthRole.ADMIN,
				passwordEncoder.encode("first-test-only")
		));

		assertThrows(
				DataIntegrityViolationException.class,
				() -> accountRepository.saveAndFlush(createAccount(
						"admin@example.com",
						AuthRole.USER,
						passwordEncoder.encode("second-test-only")
				))
		);
	}

	@Test
	void bootstrap_isIdempotentAndDoesNotOverwriteExistingAccount() {
		String existingHash = passwordEncoder.encode("existing-test-only");
		accountRepository.saveAndFlush(createAccount("admin@example.com", AuthRole.ADMIN, existingHash));
		AuthBootstrapService bootstrapService = new AuthBootstrapService(
				accountRepository,
				validator,
				" ADMIN@EXAMPLE.COM ",
				passwordEncoder.encode("replacement-test-only")
		);

		bootstrapService.run(new DefaultApplicationArguments(new String[0]));
		bootstrapService.run(new DefaultApplicationArguments(new String[0]));

		assertEquals(existingHash, accountRepository.findByEmail("admin@example.com").orElseThrow().getPasswordHash());
	}

	@Test
	void schema_rejectsUnnormalizedEmailInvalidRoleAndInvalidPasswordHash() {
		String validHash = passwordEncoder.encode("test-only");
		assertThrows(DataIntegrityViolationException.class, () -> insertRaw("ADMIN@example.com", validHash, "ADMIN"));
		assertThrows(DataIntegrityViolationException.class, () -> insertRaw("admin@example.com", validHash, "OWNER"));
		assertThrows(DataIntegrityViolationException.class, () -> insertRaw("admin@example.com", "not-a-hash", "ADMIN"));
	}

	private AuthAccount createAccount(String email, AuthRole role, String passwordHash) {
		Instant now = Instant.now();
		return new AuthAccount(UUID.randomUUID(), email, passwordHash, role, now, now);
	}

	private void insertRaw(String email, String passwordHash, String role) {
		Instant now = Instant.now();
		jdbcTemplate.update(
				"INSERT INTO auth_accounts (id, email, password_hash, role, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
				UUID.randomUUID(),
				email,
				passwordHash,
				role,
				Timestamp.from(now),
				Timestamp.from(now)
		);
	}
}