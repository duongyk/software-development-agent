package com.example.featuredemo.exception;

import jakarta.servlet.http.HttpServletRequest;
import java.time.Instant;
import java.util.List;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.security.core.AuthenticationException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@RestControllerAdvice
public class GlobalExceptionHandler {

	private static final Logger LOGGER = LoggerFactory.getLogger(GlobalExceptionHandler.class);

	@ExceptionHandler(AuthenticationException.class)
	public ResponseEntity<ApiErrorResponse> handleInvalidCredentials(HttpServletRequest request) {
		return errorResponse(
				HttpStatus.UNAUTHORIZED,
				"INVALID_CREDENTIALS",
				"Email or password is incorrect.",
				request,
				null
		);
	}

	@ExceptionHandler(MethodArgumentNotValidException.class)
	public ResponseEntity<ApiErrorResponse> handleValidation(
			MethodArgumentNotValidException exception,
			HttpServletRequest request
	) {
		List<FieldErrorDetail> fieldErrors = exception.getBindingResult()
				.getFieldErrors()
				.stream()
				.map(error -> new FieldErrorDetail(error.getField(), error.getDefaultMessage()))
				.toList();
		return errorResponse(
				HttpStatus.BAD_REQUEST,
				"VALIDATION_ERROR",
				"Request validation failed.",
				request,
				fieldErrors
		);
	}

	@ExceptionHandler(HttpMessageNotReadableException.class)
	public ResponseEntity<ApiErrorResponse> handleMalformedJson(HttpServletRequest request) {
		return errorResponse(
				HttpStatus.BAD_REQUEST,
				"INVALID_REQUEST",
				"Request body must contain valid JSON.",
				request,
				null
		);
	}

	@ExceptionHandler(DuplicateEmailException.class)
	public ResponseEntity<ApiErrorResponse> handleDuplicateEmail(HttpServletRequest request) {
		return errorResponse(
				HttpStatus.CONFLICT,
				"EMAIL_ALREADY_EXISTS",
				"A user with this email already exists.",
				request,
				null
		);
	}

	@ExceptionHandler(Exception.class)
	public ResponseEntity<ApiErrorResponse> handleUnexpected(
			Exception exception,
			HttpServletRequest request
	) {
		LOGGER.error("Unexpected error while processing request path {}", request.getRequestURI(), exception);
		return errorResponse(
				HttpStatus.INTERNAL_SERVER_ERROR,
				"INTERNAL_ERROR",
				"An unexpected error occurred.",
				request,
				null
		);
	}

	private ResponseEntity<ApiErrorResponse> errorResponse(
			HttpStatus status,
			String code,
			String message,
			HttpServletRequest request,
			List<FieldErrorDetail> fieldErrors
	) {
		ApiErrorResponse body = new ApiErrorResponse(
				Instant.now(),
				status.value(),
				code,
				message,
				request.getRequestURI(),
				fieldErrors
		);
		return ResponseEntity.status(status).body(body);
	}
}
