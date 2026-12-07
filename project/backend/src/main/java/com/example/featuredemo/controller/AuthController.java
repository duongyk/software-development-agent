package com.example.featuredemo.controller;

import com.example.featuredemo.dto.AuthenticatedUserResponse;
import com.example.featuredemo.dto.CsrfTokenResponse;
import com.example.featuredemo.dto.LoginRequest;
import com.example.featuredemo.service.AuthenticationService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContext;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.web.authentication.logout.LogoutHandler;
import org.springframework.security.web.context.SecurityContextRepository;
import org.springframework.security.web.csrf.CsrfToken;
import org.springframework.security.web.csrf.CsrfTokenRepository;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/auth")
public class AuthController {

	private final AuthenticationService authenticationService;
	private final SecurityContextRepository securityContextRepository;
	private final CsrfTokenRepository csrfTokenRepository;
	private final LogoutHandler logoutHandler;

	public AuthController(
			AuthenticationService authenticationService,
			SecurityContextRepository securityContextRepository,
			CsrfTokenRepository csrfTokenRepository,
			LogoutHandler logoutHandler
	) {
		this.authenticationService = authenticationService;
		this.securityContextRepository = securityContextRepository;
		this.csrfTokenRepository = csrfTokenRepository;
		this.logoutHandler = logoutHandler;
	}

	@GetMapping("/csrf")
	public CsrfTokenResponse csrf(CsrfToken csrfToken) {
		return new CsrfTokenResponse(csrfToken.getToken(), csrfToken.getHeaderName());
	}

	@PostMapping("/login")
	public AuthenticatedUserResponse login(
			@Valid @RequestBody LoginRequest loginRequest,
			HttpServletRequest request,
			HttpServletResponse response
	) {
		Authentication authentication = authenticationService.authenticate(loginRequest);
		request.getSession(true);
		request.changeSessionId();

		SecurityContext securityContext = SecurityContextHolder.createEmptyContext();
		securityContext.setAuthentication(authentication);
		SecurityContextHolder.setContext(securityContext);
		securityContextRepository.saveContext(securityContext, request, response);
		csrfTokenRepository.saveToken(null, request, response);

		return authenticationService.toResponse(authentication);
	}

	@GetMapping("/me")
	public AuthenticatedUserResponse currentUser(Authentication authentication) {
		return authenticationService.toResponse(authentication);
	}

	@PostMapping("/logout")
	@ResponseStatus(HttpStatus.NO_CONTENT)
	public void logout(
			HttpServletRequest request,
			HttpServletResponse response,
			Authentication authentication
	) {
		logoutHandler.logout(request, response, authentication);
	}
}