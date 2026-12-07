package com.example.featuredemo.controller;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.example.featuredemo.entity.AuthAccount;
import com.example.featuredemo.entity.AuthRole;
import com.example.featuredemo.repository.AuthAccountRepository;
import com.example.featuredemo.repository.UserRepository;
import com.jayway.jsonpath.JsonPath;
import java.time.Instant;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.mock.web.MockHttpSession;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;
import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
@Testcontainers(disabledWithoutDocker = true)
class AuthControllerSecurityTest {

	private static final String TEST_PASSWORD = "test-only-password";
	private static final PostgreSQLContainer<?> POSTGRES = new PostgreSQLContainer<>("postgres:16-alpine");

	@Container
	private static final PostgreSQLContainer<?> POSTGRES_CONTAINER = POSTGRES;

	private final MockMvc mockMvc;
	private final AuthAccountRepository accountRepository;
	private final UserRepository userRepository;
	private final PasswordEncoder passwordEncoder;

	@Autowired
	AuthControllerSecurityTest(
			MockMvc mockMvc,
			AuthAccountRepository accountRepository,
			UserRepository userRepository,
			PasswordEncoder passwordEncoder
	) {
		this.mockMvc = mockMvc;
		this.accountRepository = accountRepository;
		this.userRepository = userRepository;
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
		userRepository.deleteAll();
		accountRepository.deleteAll();
	}

	@Test
	void login_establishesRotatedSessionAndCurrentUserContainsOnlyPublicIdentity() throws Exception {
		createAccount("admin@example.com", AuthRole.ADMIN);
		CsrfSession csrfSession = csrfSession(null);
		String originalSessionId = csrfSession.session().getId();

		MvcResult loginResult = mockMvc.perform(post("/api/v1/auth/login")
					.session(csrfSession.session())
					.header("X-CSRF-TOKEN", csrfSession.token())
					.contentType(MediaType.APPLICATION_JSON)
					.content("""
							{"email":" ADMIN@EXAMPLE.COM ","password":"test-only-password"}
							"""))
				.andExpect(status().isOk())
				.andExpect(jsonPath("$.email").value("admin@example.com"))
				.andExpect(jsonPath("$.role").value("ADMIN"))
				.andExpect(jsonPath("$.password").doesNotExist())
				.andExpect(jsonPath("$.passwordHash").doesNotExist())
				.andExpect(jsonPath("$.id").doesNotExist())
				.andReturn();

		MockHttpSession authenticatedSession = (MockHttpSession) loginResult.getRequest().getSession(false);
		assertNotNull(authenticatedSession);
		assertNotEquals(originalSessionId, authenticatedSession.getId());
		mockMvc.perform(get("/api/v1/auth/me").session(authenticatedSession))
				.andExpect(status().isOk())
				.andExpect(jsonPath("$.email").value("admin@example.com"))
				.andExpect(jsonPath("$.role").value("ADMIN"))
				.andExpect(jsonPath("$.passwordHash").doesNotExist());
	}

	@Test
	void login_returnsTheSameGenericErrorForUnknownEmailAndWrongPassword() throws Exception {
		createAccount("known@example.com", AuthRole.USER);

		String unknownEmailResponse = loginFailure("missing@example.com", TEST_PASSWORD);
		String wrongPasswordResponse = loginFailure("known@example.com", "wrong-password");

		assertEquals(JsonPath.read(unknownEmailResponse, "$.code"), JsonPath.read(wrongPasswordResponse, "$.code"));
		assertEquals(
				JsonPath.read(unknownEmailResponse, "$.message"),
				JsonPath.read(wrongPasswordResponse, "$.message")
		);
		assertEquals("INVALID_CREDENTIALS", JsonPath.read(unknownEmailResponse, "$.code"));
		assertEquals("Email or password is incorrect.", JsonPath.read(wrongPasswordResponse, "$.message"));
	}

	@Test
	void login_rejectsInvalidFieldsWithSafeValidationErrors() throws Exception {
		CsrfSession csrfSession = csrfSession(null);

		mockMvc.perform(post("/api/v1/auth/login")
					.session(csrfSession.session())
					.header("X-CSRF-TOKEN", csrfSession.token())
					.contentType(MediaType.APPLICATION_JSON)
					.content("{\"email\":\"not-an-email\",\"password\":\"\"}"))
				.andExpect(status().isBadRequest())
				.andExpect(jsonPath("$.code").value("VALIDATION_ERROR"))
				.andExpect(jsonPath("$.fieldErrors.length()").value(2));
	}

	@Test
	void logout_requiresCsrfAndInvalidatesAuthenticatedSession() throws Exception {
		createAccount("admin@example.com", AuthRole.ADMIN);
		MockHttpSession session = loginAs("admin@example.com");
		CsrfSession csrfSession = csrfSession(session);

		mockMvc.perform(post("/api/v1/auth/logout")
					.session(csrfSession.session())
					.header("X-CSRF-TOKEN", csrfSession.token()))
				.andExpect(status().isNoContent());

		assertTrue(session.isInvalid());
		mockMvc.perform(get("/api/v1/auth/me"))
				.andExpect(status().isUnauthorized())
				.andExpect(jsonPath("$.code").value("AUTHENTICATION_REQUIRED"));
	}

	@Test
	void unsafeRequestsWithoutCsrfAreRejected() throws Exception {
		mockMvc.perform(post("/api/v1/auth/login")
					.contentType(MediaType.APPLICATION_JSON)
					.content("{\"email\":\"admin@example.com\",\"password\":\"test-only-password\"}"))
				.andExpect(status().isForbidden())
				.andExpect(jsonPath("$.code").value("ACCESS_DENIED"));

		mockMvc.perform(post("/api/v1/users")
					.contentType(MediaType.APPLICATION_JSON)
					.content("{\"name\":\"Test User\",\"email\":\"test@example.com\",\"password\":\"initial-password\",\"role\":\"USER\"}"))
				.andExpect(status().isForbidden());
	}

	@Test
	void createUserEndpointRequiresAdminAndCreatesProfileAndAccount() throws Exception {
		createAccount("user@example.com", AuthRole.USER);
		createAccount("admin@example.com", AuthRole.ADMIN);
		CsrfSession anonymousCsrf = csrfSession(null);
		mockMvc.perform(post("/api/v1/users")
					.session(anonymousCsrf.session())
					.header("X-CSRF-TOKEN", anonymousCsrf.token())
					.contentType(MediaType.APPLICATION_JSON)
					.content("{\"name\":\"Test User\",\"email\":\"test@example.com\",\"password\":\"initial-password\",\"role\":\"USER\"}"))
				.andExpect(status().isUnauthorized());

		MockHttpSession userSession = loginAs("user@example.com");
		CsrfSession userCsrf = csrfSession(userSession);
		mockMvc.perform(post("/api/v1/users")
					.session(userCsrf.session())
					.header("X-CSRF-TOKEN", userCsrf.token())
					.contentType(MediaType.APPLICATION_JSON)
					.content("{\"name\":\"Test User\",\"email\":\"test@example.com\",\"password\":\"initial-password\",\"role\":\"USER\"}"))
				.andExpect(status().isForbidden());

		MockHttpSession adminSession = loginAs("admin@example.com");
		CsrfSession adminCsrf = csrfSession(adminSession);
		mockMvc.perform(post("/api/v1/users")
					.session(adminCsrf.session())
					.header("X-CSRF-TOKEN", adminCsrf.token())
					.contentType(MediaType.APPLICATION_JSON)
					.content("{\"name\":\"Test User\",\"email\":\"test@example.com\",\"password\":\"initial-password\",\"role\":\"ADMIN\"}"))
				.andExpect(status().isCreated())
				.andExpect(jsonPath("$.name").value("Test User"))
				.andExpect(jsonPath("$.email").value("test@example.com"))
				.andExpect(jsonPath("$.status").value("ACTIVE"))
				.andExpect(jsonPath("$.role").value("ADMIN"))
				.andExpect(jsonPath("$.password").doesNotExist())
				.andExpect(jsonPath("$.passwordHash").doesNotExist())
				.andExpect(jsonPath("$.databaseId").doesNotExist());
	}

	private void createAccount(String email, AuthRole role) {
		Instant now = Instant.now();
		accountRepository.saveAndFlush(new AuthAccount(
				UUID.randomUUID(),
				email,
				passwordEncoder.encode(TEST_PASSWORD),
				role,
				now,
				now
		));
	}

	private MockHttpSession loginAs(String email) throws Exception {
		CsrfSession csrfSession = csrfSession(null);
		MvcResult result = mockMvc.perform(post("/api/v1/auth/login")
					.session(csrfSession.session())
					.header("X-CSRF-TOKEN", csrfSession.token())
					.contentType(MediaType.APPLICATION_JSON)
					.content("""
							{"email":"%s","password":"%s"}
							""".formatted(email, TEST_PASSWORD)))
				.andExpect(status().isOk())
				.andReturn();
		return (MockHttpSession) result.getRequest().getSession(false);
	}

	private String loginFailure(String email, String password) throws Exception {
		CsrfSession csrfSession = csrfSession(null);
		MvcResult result = mockMvc.perform(post("/api/v1/auth/login")
					.session(csrfSession.session())
					.header("X-CSRF-TOKEN", csrfSession.token())
					.contentType(MediaType.APPLICATION_JSON)
					.content("""
							{"email":"%s","password":"%s"}
							""".formatted(email, password)))
				.andExpect(status().isUnauthorized())
				.andReturn();
		return result.getResponse().getContentAsString();
	}

	private CsrfSession csrfSession(MockHttpSession existingSession) throws Exception {
		var request = get("/api/v1/auth/csrf");
		if (existingSession != null) {
			request.session(existingSession);
		}
		MvcResult result = mockMvc.perform(request)
				.andExpect(status().isOk())
				.andExpect(jsonPath("$.headerName").value("X-CSRF-TOKEN"))
				.andReturn();
		String token = JsonPath.read(result.getResponse().getContentAsString(), "$.token");
		MockHttpSession session = (MockHttpSession) result.getRequest().getSession(false);
		assertNotNull(session);
		return new CsrfSession(session, token);
	}

	private record CsrfSession(MockHttpSession session, String token) {
	}
}