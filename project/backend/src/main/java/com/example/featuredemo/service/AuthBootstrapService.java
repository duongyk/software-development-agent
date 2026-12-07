package com.example.featuredemo.service;

import com.example.featuredemo.repository.AuthAccountRepository;
import jakarta.validation.ConstraintViolation;
import jakarta.validation.Validator;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import java.time.Instant;
import java.util.Set;
import java.util.UUID;
import java.util.regex.Pattern;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.stereotype.Component;

@Component
public class AuthBootstrapService implements ApplicationRunner {

	private static final Pattern BCRYPT_HASH = Pattern.compile("^\\$2[aby]\\$\\d{2}\\$[./A-Za-z0-9]{53}$");

	private final AuthAccountRepository accountRepository;
	private final Validator validator;
	private final String configuredEmail;
	private final String configuredPasswordHash;

	public AuthBootstrapService(
			AuthAccountRepository accountRepository,
			Validator validator,
			@Value("${app.auth.bootstrap-admin.email:}") String configuredEmail,
			@Value("${app.auth.bootstrap-admin.password-hash:}") String configuredPasswordHash
	) {
		this.accountRepository = accountRepository;
		this.validator = validator;
		this.configuredEmail = configuredEmail;
		this.configuredPasswordHash = configuredPasswordHash;
	}

	@Override
	public void run(ApplicationArguments arguments) {
		boolean emailMissing = configuredEmail.isBlank();
		boolean hashMissing = configuredPasswordHash.isBlank();
		if (emailMissing && hashMissing) {
			return;
		}
		if (emailMissing || hashMissing) {
			throw new IllegalStateException("Both bootstrap administrator environment variables must be configured together.");
		}

		String normalizedEmail = configuredEmail.trim().toLowerCase(java.util.Locale.ROOT);
		Set<ConstraintViolation<BootstrapEmail>> emailErrors = validator.validate(new BootstrapEmail(normalizedEmail));
		if (!emailErrors.isEmpty() || !BCRYPT_HASH.matcher(configuredPasswordHash).matches()) {
			throw new IllegalStateException("Bootstrap administrator configuration is invalid.");
		}

		accountRepository.insertAdminIfAbsent(
				UUID.randomUUID(),
				normalizedEmail,
				configuredPasswordHash,
				Instant.now()
		);
	}

	private record BootstrapEmail(
			@NotBlank @Email @Size(max = 254) String value
	) {
	}
}