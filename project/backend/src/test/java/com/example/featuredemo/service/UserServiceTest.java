package com.example.featuredemo.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.example.featuredemo.dto.CreateUserRequest;
import com.example.featuredemo.dto.UserResponse;
import com.example.featuredemo.entity.AuthAccount;
import com.example.featuredemo.entity.AuthRole;
import com.example.featuredemo.entity.User;
import com.example.featuredemo.entity.UserStatus;
import com.example.featuredemo.exception.DuplicateEmailException;
import com.example.featuredemo.mapper.UserMapper;
import com.example.featuredemo.repository.AuthAccountRepository;
import com.example.featuredemo.repository.UserRepository;
import java.time.Instant;
import java.util.UUID;
import org.hibernate.exception.ConstraintViolationException;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.ArgumentCaptor;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.dao.DataIntegrityViolationException;

@ExtendWith(MockitoExtension.class)
class UserServiceTest {

	@Mock
import org.springframework.security.crypto.password.PasswordEncoder;
	private UserRepository userRepository;

	private UserService userService;
	@Mock
	private AuthAccountRepository authAccountRepository;
	@Mock
	private PasswordEncoder passwordEncoder;

	@BeforeEach
	void setUp() {
		userService = new UserService(userRepository, authAccountRepository, new UserMapper(), passwordEncoder);
	}

	@Test
	void createUser_normalizesValuesAndSetsActiveStatus() {
		when(userRepository.existsByEmailIgnoreCase("user@example.com")).thenReturn(false);
		when(passwordEncoder.encode("initial-password")).thenReturn("bcrypt-test-hash");
		when(userRepository.saveAndFlush(any(User.class))).thenAnswer(invocation -> {
			User user = invocation.getArgument(0);
			return user;
		});
		when(authAccountRepository.saveAndFlush(any(AuthAccount.class))).thenAnswer(invocation -> invocation.getArgument(0));

		UserResponse response = userService.createUser(
				new CreateUserRequest("  Nguyen Van A  ", " USER@EXAMPLE.COM ", "initial-password", AuthRole.USER)
		);

		ArgumentCaptor<User> userCaptor = ArgumentCaptor.forClass(User.class);
		verify(userRepository).saveAndFlush(userCaptor.capture());
		User savedUser = userCaptor.getValue();
		assertEquals("Nguyen Van A", savedUser.getName());
		assertEquals("user@example.com", savedUser.getEmail());
		assertEquals(UserStatus.ACTIVE, savedUser.getStatus());
		assertEquals(savedUser.getId(), response.id());
		assertEquals(savedUser.getName(), response.name());
		assertEquals(savedUser.getEmail(), response.email());
		assertEquals(UserStatus.ACTIVE, response.status());
		assertEquals(AuthRole.USER, response.role());

		ArgumentCaptor<AuthAccount> accountCaptor = ArgumentCaptor.forClass(AuthAccount.class);
		verify(authAccountRepository).saveAndFlush(accountCaptor.capture());
		assertEquals("user@example.com", accountCaptor.getValue().getEmail());
		assertEquals("bcrypt-test-hash", accountCaptor.getValue().getPasswordHash());
		assertEquals(AuthRole.USER, accountCaptor.getValue().getRole());
		verify(passwordEncoder).encode("initial-password");
	}

	@Test
	void createUser_rejectsExistingEmailWithoutSaving() {
		when(userRepository.existsByEmailIgnoreCase("user@example.com")).thenReturn(true);

		assertThrows(
				DuplicateEmailException.class,
				() -> userService.createUser(
						new CreateUserRequest("User", "USER@example.com", "initial-password", AuthRole.USER)
				)
		);

		verify(userRepository, never()).saveAndFlush(any(User.class));
		verify(authAccountRepository, never()).saveAndFlush(any(AuthAccount.class));
	}

	@Test
	void createUser_mapsDatabaseEmailConstraintRaceToConflict() {
		when(userRepository.existsByEmailIgnoreCase("user@example.com")).thenReturn(false);
		ConstraintViolationException constraintViolation = new ConstraintViolationException(
				"duplicate email",
				null,
				"uk_users_email"
		);
		when(userRepository.saveAndFlush(any(User.class))).thenThrow(
				new DataIntegrityViolationException("database constraint violation", constraintViolation)
		);

		assertThrows(
				DuplicateEmailException.class,
				() -> userService.createUser(
						new CreateUserRequest("User", "user@example.com", "initial-password", AuthRole.USER)
				)
		);
	}
}
