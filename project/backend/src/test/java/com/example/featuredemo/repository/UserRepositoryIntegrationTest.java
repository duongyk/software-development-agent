package com.example.featuredemo.repository;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.example.featuredemo.dto.CreateUserRequest;
import com.example.featuredemo.dto.UserResponse;
import com.example.featuredemo.entity.AuthAccount;
import com.example.featuredemo.entity.AuthRole;
import com.example.featuredemo.entity.User;
import com.example.featuredemo.entity.UserStatus;
import com.example.featuredemo.service.UserService;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;

@SpringBootTest
@ActiveProfiles("test")
@Testcontainers(disabledWithoutDocker = true)
class UserRepositoryIntegrationTest {

	@Container
	private static final PostgreSQLContainer<?> POSTGRES = new PostgreSQLContainer<>("postgres:16-alpine");

	private final UserRepository userRepository;
	private final AuthAccountRepository authAccountRepository;
	private final UserService userService;
	private final PasswordEncoder passwordEncoder;

	@Autowired
	UserRepositoryIntegrationTest(
			UserRepository userRepository,
			AuthAccountRepository authAccountRepository,
			UserService userService,
			PasswordEncoder passwordEncoder
	) {
		this.userRepository = userRepository;
		this.authAccountRepository = authAccountRepository;
		this.userService = userService;
		this.passwordEncoder = passwordEncoder;
	}

	@DynamicPropertySource
	static void configureDatabase(DynamicPropertyRegistry registry) {
		registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
		registry.add("spring.datasource.username", POSTGRES::getUsername);
		registry.add("spring.datasource.password", POSTGRES::getPassword);
	}

	@BeforeEach
	void cleanDatabase() {
		authAccountRepository.deleteAll();
		userRepository.deleteAll();
	}

	@Test
	void saveAndFindByEmailIgnoreCase_persistsPublicUserFields() {
		User user = new User(
				UUID.randomUUID(),
				"Nguyen Van A",
				"user@example.com",
				UserStatus.ACTIVE
		);

		User saved = userRepository.saveAndFlush(user);

		User found = userRepository.findByEmailIgnoreCase("USER@example.com").orElseThrow();
		assertEquals(saved.getId(), found.getId());
		assertEquals("Nguyen Van A", found.getName());
		assertEquals("user@example.com", found.getEmail());
		assertEquals(UserStatus.ACTIVE, found.getStatus());
		assertTrue(found.getCreatedAt() != null);
		assertTrue(found.getUpdatedAt() != null);
	}

	@Test
	void saveAndFlush_rejectsDuplicateEmailAtDatabaseConstraint() {
		userRepository.saveAndFlush(new User(
				UUID.randomUUID(),
				"First User",
				"user@example.com",
				UserStatus.ACTIVE
		));

		assertThrows(
				DataIntegrityViolationException.class,
				() -> userRepository.saveAndFlush(new User(
						UUID.randomUUID(),
						"Second User",
						"user@example.com",
						UserStatus.ACTIVE
				))
		);
	}

	@Test
	void createUser_persistsProfileAndBcryptAccountWithSelectedRoleAtomically() {
		UserResponse response = userService.createUser(new CreateUserRequest(
				"New Admin",
				" NEW.ADMIN@EXAMPLE.COM ",
				"integration-password",
				AuthRole.ADMIN
		));

		User profile = userRepository.findByEmailIgnoreCase("new.admin@example.com").orElseThrow();
		AuthAccount account = authAccountRepository.findByEmail("new.admin@example.com").orElseThrow();

		assertEquals(profile.getId(), response.id());
		assertEquals("new.admin@example.com", response.email());
		assertEquals(AuthRole.ADMIN, response.role());
		assertEquals("new.admin@example.com", account.getEmail());
		assertEquals(AuthRole.ADMIN, account.getRole());
		assertTrue(passwordEncoder.matches("integration-password", account.getPasswordHash()));
		assertTrue(!account.getPasswordHash().equals("integration-password"));
	}

	@Test
	void createUser_rollsBackProfileWhenAccountPersistenceFails() {
		assertThrows(
				DataIntegrityViolationException.class,
				() -> userService.createUser(new CreateUserRequest(
						"Atomic User",
						"atomic.user@example.com",
						"integration-password",
						null
				))
		);

		assertTrue(userRepository.findByEmailIgnoreCase("atomic.user@example.com").isEmpty());
		assertTrue(authAccountRepository.findByEmail("atomic.user@example.com").isEmpty());
	}
}
