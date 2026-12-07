package com.example.featuredemo.service;

import com.example.featuredemo.entity.AuthAccount;
import com.example.featuredemo.repository.AuthAccountRepository;
import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.stereotype.Service;

@Service
public class AccountUserDetailsService implements UserDetailsService {

	private final AuthAccountRepository accountRepository;

	public AccountUserDetailsService(AuthAccountRepository accountRepository) {
		this.accountRepository = accountRepository;
	}

	@Override
	public UserDetails loadUserByUsername(String username) throws UsernameNotFoundException {
		AuthAccount account = accountRepository.findByEmail(username)
				.orElseThrow(() -> new UsernameNotFoundException("Invalid credentials."));

		return User.withUsername(account.getEmail())
				.password(account.getPasswordHash())
				.roles(account.getRole().name())
				.build();
	}
}