package com.example.featuredemo.dto;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.Size;
import java.util.Locale;
import com.example.featuredemo.validation.BcryptCompatiblePassword;

public record LoginRequest(
		@NotBlank @Email @Size(max = 254) String email,
		@NotEmpty @Size(max = 72) @BcryptCompatiblePassword String password
) {
	public LoginRequest {
		if (email != null) {
			email = email.trim().toLowerCase(Locale.ROOT);
		}
	}
}