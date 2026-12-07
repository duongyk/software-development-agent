package com.example.featuredemo.mapper;

import com.example.featuredemo.dto.UserResponse;
import com.example.featuredemo.entity.AuthRole;
import com.example.featuredemo.entity.User;
import org.springframework.stereotype.Component;

@Component
public class UserMapper {

	public UserResponse toResponse(User user, AuthRole role) {
		return new UserResponse(
				user.getId(),
				user.getName(),
				user.getEmail(),
				user.getStatus(),
				role,
				user.getCreatedAt(),
				user.getUpdatedAt()
		);
	}
}
