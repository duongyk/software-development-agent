package com.example.featuredemo.controller;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import static org.hamcrest.Matchers.containsString;
import static org.hamcrest.Matchers.not;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.example.featuredemo.dto.CreateUserRequest;
import com.example.featuredemo.dto.UserResponse;
import com.example.featuredemo.entity.AuthRole;
import com.example.featuredemo.entity.UserStatus;
import com.example.featuredemo.exception.DuplicateEmailException;
import com.example.featuredemo.exception.GlobalExceptionHandler;
import com.example.featuredemo.service.UserService;
import java.time.Instant;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.springframework.http.MediaType;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;

@ExtendWith(MockitoExtension.class)
class UserControllerTest {

	private MockMvc mockMvc;

	@Mock
	private UserService userService;

	@BeforeEach
	void setUp() {
		mockMvc = MockMvcBuilders.standaloneSetup(new UserController(userService))
				.setControllerAdvice(new GlobalExceptionHandler())
				.build();
	}

	@Test
	void createUser_returnsCreatedUserAndNormalizedRequest() throws Exception {
		UUID userId = UUID.randomUUID();
		Instant timestamp = Instant.parse("2026-12-03T10:00:00Z");
		when(userService.createUser(any(CreateUserRequest.class))).thenReturn(
				new UserResponse(
						userId,
						"Nguyen Van A",
						"user@example.com",
						UserStatus.ACTIVE,
						AuthRole.USER,
						timestamp,
						timestamp
				)
		);

		mockMvc.perform(post("/api/v1/users")
						.contentType(MediaType.APPLICATION_JSON)
				.content("""
					{"name":"  Nguyen Van A  ","email":" USER@EXAMPLE.COM ","password":"initial-password","role":"USER"}
					"""))
				.andExpect(status().isCreated())
				.andExpect(jsonPath("$.id").value(userId.toString()))
				.andExpect(jsonPath("$.name").value("Nguyen Van A"))
				.andExpect(jsonPath("$.email").value("user@example.com"))
				.andExpect(jsonPath("$.status").value("ACTIVE"))
				.andExpect(jsonPath("$.role").value("USER"))
				.andExpect(jsonPath("$.password").doesNotExist())
				.andExpect(jsonPath("$.passwordHash").doesNotExist())
				.andExpect(jsonPath("$.databaseId").doesNotExist());

		verify(userService).createUser(
				new CreateUserRequest("Nguyen Van A", "user@example.com", "initial-password", AuthRole.USER)
		);
	}

	@Test
	void createUser_rejectsMissingName() throws Exception {
		assertValidationError(
				"{\"email\":\"user@example.com\",\"password\":\"initial-password\",\"role\":\"USER\"}",
				"name"
		);
	}

	@Test
	void createUser_rejectsBlankName() throws Exception {
		assertValidationError(
				"{\"name\":\"   \",\"email\":\"user@example.com\",\"password\":\"initial-password\",\"role\":\"USER\"}",
				"name"
		);
	}

	@Test
	void createUser_rejectsNameLongerThanOneHundredCharacters() throws Exception {
		String longName = "n".repeat(101);
		assertValidationError(
				"{\"name\":\"" + longName + "\",\"email\":\"user@example.com\",\"password\":\"initial-password\",\"role\":\"USER\"}",
				"name"
		);
	}

	@Test
	void createUser_acceptsNameAtTrimmedMaximumLength() throws Exception {
		String trimmedName = "n".repeat(100);
		when(userService.createUser(any(CreateUserRequest.class))).thenReturn(
				new UserResponse(
						UUID.randomUUID(),
						trimmedName,
						"user@example.com",
						UserStatus.ACTIVE,
						AuthRole.USER,
						Instant.now(),
						Instant.now()
				)
		);

		mockMvc.perform(post("/api/v1/users")
						.contentType(MediaType.APPLICATION_JSON)
				.content("{\"name\":\"  " + trimmedName
					+ "  \",\"email\":\"user@example.com\",\"password\":\"initial-password\",\"role\":\"USER\"}"))
				.andExpect(status().isCreated())
				.andExpect(jsonPath("$.name").value(trimmedName));
	}

	@Test
	void createUser_rejectsMissingEmail() throws Exception {
		assertValidationError(
				"{\"name\":\"User\",\"password\":\"initial-password\",\"role\":\"USER\"}",
				"email"
		);
	}

	@Test
	void createUser_rejectsMalformedEmail() throws Exception {
		assertValidationError(
				"{\"name\":\"User\",\"email\":\"not-an-email\",\"password\":\"initial-password\",\"role\":\"USER\"}",
				"email"
		);
	}

	@Test
	void createUser_rejectsPasswordOutsideEightToSeventyTwoCharacters() throws Exception {
		assertValidationError(
				"{\"name\":\"User\",\"email\":\"user@example.com\",\"password\":\"short\",\"role\":\"USER\"}",
				"password"
		);
		assertValidationError(
				"{\"name\":\"User\",\"email\":\"user@example.com\",\"password\":\""
						+ "p".repeat(73) + "\",\"role\":\"USER\"}",
				"password"
		);
	}

	@Test
	void createUser_rejectsPasswordOverBcryptUtf8ByteLimit() throws Exception {
		String multibytePassword = "é".repeat(37);
		assertValidationError(
				"{\"name\":\"User\",\"email\":\"user@example.com\",\"password\":\""
						+ multibytePassword + "\",\"role\":\"USER\"}",
				"password"
		);
	}

	@Test
	void createUser_rejectsMissingRole() throws Exception {
		assertValidationError(
				"{\"name\":\"User\",\"email\":\"user@example.com\",\"password\":\"initial-password\"}",
				"role"
		);
	}

	@Test
	void createUser_returnsConflictForDuplicateEmail() throws Exception {
		when(userService.createUser(any(CreateUserRequest.class))).thenThrow(new DuplicateEmailException());

		mockMvc.perform(post("/api/v1/users")
						.contentType(MediaType.APPLICATION_JSON)
				.content("{\"name\":\"User\",\"email\":\"user@example.com\",\"password\":\"initial-password\",\"role\":\"USER\"}"))
				.andExpect(status().isConflict())
				.andExpect(jsonPath("$.code").value("EMAIL_ALREADY_EXISTS"))
				.andExpect(jsonPath("$.status").value(409));
	}

	@Test
	void createUser_doesNotExposeUnexpectedExceptionDetails() throws Exception {
		when(userService.createUser(any(CreateUserRequest.class))).thenThrow(
				new IllegalStateException("private diagnostic detail")
		);

		mockMvc.perform(post("/api/v1/users")
						.contentType(MediaType.APPLICATION_JSON)
				.content("{\"name\":\"User\",\"email\":\"user@example.com\",\"password\":\"initial-password\",\"role\":\"USER\"}"))
				.andExpect(status().isInternalServerError())
				.andExpect(jsonPath("$.code").value("INTERNAL_ERROR"))
				.andExpect(jsonPath("$.message").value("An unexpected error occurred."))
				.andExpect(jsonPath("$.stackTrace").doesNotExist())
				.andExpect(jsonPath("$.exception").doesNotExist())
				.andExpect(content().string(not(containsString("private diagnostic detail"))))
				.andExpect(content().string(not(containsString("IllegalStateException"))));
	}

	private void assertValidationError(String requestBody, String field) throws Exception {
		mockMvc.perform(post("/api/v1/users")
						.contentType(MediaType.APPLICATION_JSON)
						.content(requestBody))
				.andExpect(status().isBadRequest())
				.andExpect(jsonPath("$.code").value("VALIDATION_ERROR"))
				.andExpect(jsonPath("$.fieldErrors[0].field").value(field));
	}
}
