package com.example.featuredemo.dto;

import com.example.featuredemo.entity.AuthRole;

public record AuthenticatedUserResponse(String email, AuthRole role) {
}