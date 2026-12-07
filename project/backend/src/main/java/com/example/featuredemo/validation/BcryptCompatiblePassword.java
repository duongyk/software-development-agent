package com.example.featuredemo.validation;

import jakarta.validation.Constraint;
import jakarta.validation.Payload;
import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

@Constraint(validatedBy = BcryptCompatiblePasswordValidator.class)
@Target({ElementType.FIELD, ElementType.PARAMETER, ElementType.RECORD_COMPONENT})
@Retention(RetentionPolicy.RUNTIME)
public @interface BcryptCompatiblePassword {

	String message() default "Password must not exceed 72 UTF-8 bytes.";

	Class<?>[] groups() default {};

	Class<? extends Payload>[] payload() default {};
}