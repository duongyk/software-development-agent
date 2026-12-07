package com.example.featuredemo.service;

import com.example.featuredemo.dto.AuthenticatedUserResponse;
import com.example.featuredemo.dto.LoginRequest;
import com.example.featuredemo.entity.AuthRole;
import java.util.Objects;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.stereotype.Service;

@Service
public class AuthenticationService {

	private final AuthenticationManager authenticationManager;

	public AuthenticationService(AuthenticationManager authenticationManager) {
		this.authenticationManager = authenticationManager;
	}

	public Authentication authenticate(LoginRequest request) {
		return authenticationManager.authenticate(
				UsernamePasswordAuthenticationToken.unauthenticated(request.email(), request.password())
		);
	}

	public AuthenticatedUserResponse toResponse(Authentication authentication) {
		String roleAuthority = authentication.getAuthorities().stream()
				.map(GrantedAuthority::getAuthority)
				.filter(authority -> authority.startsWith("ROLE_"))
				.findFirst()
				.orElseThrow(() -> new IllegalStateException("Authenticated account has no supported role."));

		AuthRole role = AuthRole.valueOf(roleAuthority.substring("ROLE_".length()));
		return new AuthenticatedUserResponse(Objects.toString(authentication.getName()), role);
	}
}