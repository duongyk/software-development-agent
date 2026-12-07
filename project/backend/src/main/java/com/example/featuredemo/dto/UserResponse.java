package com.example.featuredemo.dto;

import com.example.featuredemo.entity.UserStatus;
import com.example.featuredemo.entity.AuthRole;
import java.time.Instant;
import java.util.UUID;

public record UserResponse(
		UUID id,
		String name,
		String email,
		UserStatus status,
		AuthRole role,
		Instant createdAt,
		Instant updatedAt
) {
}
