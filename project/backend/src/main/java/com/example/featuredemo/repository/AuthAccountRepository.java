package com.example.featuredemo.repository;

import com.example.featuredemo.entity.AuthAccount;
import java.time.Instant;
import java.util.Optional;
import java.util.UUID;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.transaction.annotation.Transactional;

public interface AuthAccountRepository extends JpaRepository<AuthAccount, UUID> {

	Optional<AuthAccount> findByEmail(String email);

	boolean existsByEmail(String email);

	@Modifying
	@Transactional
	@Query(
				value = """
						INSERT INTO auth_accounts (id, email, password_hash, role, created_at, updated_at)
						VALUES (:id, :email, :passwordHash, 'ADMIN', :timestamp, :timestamp)
						ON CONFLICT (email) DO NOTHING
						""",
				nativeQuery = true
	)
	int insertAdminIfAbsent(
			@Param("id") UUID id,
			@Param("email") String email,
			@Param("passwordHash") String passwordHash,
			@Param("timestamp") Instant timestamp
	);
}