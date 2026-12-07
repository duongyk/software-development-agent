package com.example.featuredemo.dto;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import com.example.featuredemo.entity.AuthRole;
import com.example.featuredemo.validation.BcryptCompatiblePassword;
import java.util.Locale;

public record CreateUserRequest(
		@NotBlank
		@Size(max = 100)
		String name,
		@NotBlank
		@Email
		@Size(max = 254)
		String email,
		@NotBlank
		@Size(min = 8, max = 72)
		@BcryptCompatiblePassword
		String password,
		@NotNull
		AuthRole role
) {

	public CreateUserRequest {
		if (name != null) {
			name = name.trim();
		}
		if (email != null) {
			email = email.trim().toLowerCase(Locale.ROOT);
		}
	}
}
