package com.example.featuredemo.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.example.featuredemo.dto.AuthenticatedUserResponse;
import com.example.featuredemo.dto.LoginRequest;
import com.example.featuredemo.entity.AuthRole;
import java.util.List;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.ArgumentCaptor;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.authority.SimpleGrantedAuthority;

@ExtendWith(MockitoExtension.class)
class AuthenticationServiceTest {

	@Mock
	private AuthenticationManager authenticationManager;

	private AuthenticationService authenticationService;

	@BeforeEach
	void setUp() {
		authenticationService = new AuthenticationService(authenticationManager);
	}

	@Test
	void authenticate_normalizesEmailAndPreservesPasswordExactly() {
		Authentication authenticated = UsernamePasswordAuthenticationToken.authenticated(
				"admin@example.com",
				"not-returned",
				List.of(new SimpleGrantedAuthority("ROLE_ADMIN"))
		);
		when(authenticationManager.authenticate(any(Authentication.class))).thenReturn(authenticated);

		authenticationService.authenticate(new LoginRequest(" ADMIN@EXAMPLE.COM ", "  password  "));

		ArgumentCaptor<Authentication> authenticationCaptor = ArgumentCaptor.forClass(Authentication.class);
		verify(authenticationManager).authenticate(authenticationCaptor.capture());
		UsernamePasswordAuthenticationToken requestToken =
				(UsernamePasswordAuthenticationToken) authenticationCaptor.getValue();
		assertEquals("admin@example.com", requestToken.getPrincipal());
		assertEquals("  password  ", requestToken.getCredentials());
	}

	@Test
	void toResponse_returnsOnlyEmailAndRole() {
		Authentication authenticated = UsernamePasswordAuthenticationToken.authenticated(
				"admin@example.com",
				"not-returned",
				List.of(new SimpleGrantedAuthority("ROLE_ADMIN"))
		);

		assertEquals(
				new AuthenticatedUserResponse("admin@example.com", AuthRole.ADMIN),
				authenticationService.toResponse(authenticated)
		);
	}
}