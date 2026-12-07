package com.example.featuredemo.service;

import com.example.featuredemo.dto.CreateUserRequest;
import com.example.featuredemo.dto.UserResponse;
import com.example.featuredemo.entity.AuthAccount;
import com.example.featuredemo.entity.AuthRole;
import com.example.featuredemo.entity.User;
import com.example.featuredemo.entity.UserStatus;
import com.example.featuredemo.exception.DuplicateEmailException;
import com.example.featuredemo.mapper.UserMapper;
import com.example.featuredemo.repository.AuthAccountRepository;
import com.example.featuredemo.repository.UserRepository;
import java.time.Instant;
import java.util.Locale;
import java.util.UUID;
import org.hibernate.exception.ConstraintViolationException;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class UserService {

	private static final String EMAIL_UNIQUE_CONSTRAINT = "uk_users_email";

	private final UserRepository userRepository;
	private final AuthAccountRepository authAccountRepository;
	private final UserMapper userMapper;
	private final PasswordEncoder passwordEncoder;

	public UserService(
			UserRepository userRepository,
			AuthAccountRepository authAccountRepository,
			UserMapper userMapper,
			PasswordEncoder passwordEncoder
	) {
		this.userRepository = userRepository;
		this.authAccountRepository = authAccountRepository;
		this.userMapper = userMapper;
		this.passwordEncoder = passwordEncoder;
	}

	@Transactional
	public UserResponse createUser(CreateUserRequest request) {
		String normalizedEmail = normalizeEmail(request.email());
		if (userRepository.existsByEmailIgnoreCase(normalizedEmail)
				|| authAccountRepository.existsByEmail(normalizedEmail)) {
			throw new DuplicateEmailException();
		}

		User user = new User(
				UUID.randomUUID(),
				request.name().trim(),
				normalizedEmail,
				UserStatus.ACTIVE
		);

		try {
			User savedUser = userRepository.saveAndFlush(user);
			Instant now = Instant.now();
			authAccountRepository.saveAndFlush(new AuthAccount(
					UUID.randomUUID(),
					normalizedEmail,
					passwordEncoder.encode(request.password()),
					request.role(),
					now,
					now
			));
			return userMapper.toResponse(savedUser, request.role());
		} catch (DataIntegrityViolationException exception) {
			if (isEmailUniqueConstraintViolation(exception)) {
				throw new DuplicateEmailException(exception);
			}
			throw exception;
		}
	}

	private String normalizeEmail(String email) {
		return email.trim().toLowerCase(Locale.ROOT);
	}

	private boolean isEmailUniqueConstraintViolation(Throwable exception) {
		Throwable current = exception;
		while (current != null) {
			if (current instanceof ConstraintViolationException violation
				&& (EMAIL_UNIQUE_CONSTRAINT.equals(violation.getConstraintName())
						|| "uk_auth_accounts_email".equals(violation.getConstraintName()))) {
				return true;
			}
			current = current.getCause();
		}
		return false;
	}
}
