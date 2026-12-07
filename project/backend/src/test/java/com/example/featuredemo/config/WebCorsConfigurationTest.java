package com.example.featuredemo.config;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;
import org.springframework.mock.web.MockHttpServletRequest;
import org.springframework.web.cors.CorsConfiguration;
import org.springframework.web.cors.CorsConfigurationSource;

class WebCorsConfigurationTest {

	@Test
	void corsConfiguration_allowsCredentialsOnlyForExplicitOrigin() {
		CorsConfigurationSource source = new WebCorsConfiguration("http://localhost:5173").corsConfigurationSource();
		CorsConfiguration configuration = source.getCorsConfiguration(
				new MockHttpServletRequest("GET", "/api/v1/auth/csrf")
		);

		assertEquals(List.of("http://localhost:5173"), configuration.getAllowedOrigins());
		assertEquals(List.of("GET", "POST", "OPTIONS"), configuration.getAllowedMethods());
		assertEquals(List.of("Content-Type", "X-CSRF-TOKEN"), configuration.getAllowedHeaders());
		assertTrue(configuration.getAllowCredentials());
	}

	@Test
	void constructor_rejectsWildcardOriginWhenCredentialsAreEnabled() {
		assertThrows(IllegalArgumentException.class, () -> new WebCorsConfiguration("*"));
	}
}