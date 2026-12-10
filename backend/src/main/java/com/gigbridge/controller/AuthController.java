
package com.gigbridge.controller;

import com.gigbridge.entity.User;
import com.gigbridge.repository.UserRepository;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;

import java.util.Map;

@RestController
@RequestMapping("/api/auth")
@CrossOrigin(origins = "*")
public class AuthController {

    private final UserRepository userRepository;
    private final BCryptPasswordEncoder encoder =
            new BCryptPasswordEncoder();

    public AuthController(UserRepository userRepository) {
        this.userRepository = userRepository;
    }

    public record RegisterRequest(
            String name,
            String email,
            String password,
            String role
    ) {}

    public record LoginRequest(String email, String password) {}

    public record AuthResponse(
            Long id,
            String name,
            String email,
            String role
    ) {}

    @PostMapping("/register")
    public ResponseEntity<?> register(
            @RequestBody RegisterRequest request) {

        if (request.name() == null || request.email() == null ||
            request.password() == null || request.role() == null ||
            request.name().isBlank() || request.email().isBlank()) {

            return ResponseEntity.badRequest()
                    .body(Map.of("message", "All fields are required"));
        }

        String role = request.role().trim().toUpperCase();
        String email = request.email().trim().toLowerCase();

        if (!role.equals("BUYER") && !role.equals("SELLER")) {
            return ResponseEntity.badRequest()
                    .body(Map.of("message", "Invalid account role"));
        }

        if (request.password().length() < 8) {
            return ResponseEntity.badRequest()
                    .body(Map.of("message", "Password must have at least 8 characters"));
        }

        if (userRepository.existsByEmail(email)) {
            return ResponseEntity.status(HttpStatus.CONFLICT)
                    .body(Map.of("message", "Email already registered"));
        }

        User user = new User(
                request.name().trim(),
                email,
                encoder.encode(request.password()),
                role
        );

        User saved = userRepository.save(user);

        return ResponseEntity.status(HttpStatus.CREATED).body(
                new AuthResponse(
                        saved.getId(),
                        saved.getName(),
                        saved.getEmail(),
                        saved.getRole()
                )
        );
    }

    @PostMapping("/login")
    public ResponseEntity<?> login(
            @RequestBody LoginRequest request) {

        if (request.email() == null || request.password() == null) {
            return ResponseEntity.badRequest()
                    .body(Map.of("message", "Email and password are required"));
        }

        User user = userRepository
                .findByEmail(request.email().trim().toLowerCase())
                .orElse(null);

        if (user == null ||
            !encoder.matches(request.password(), user.getPasswordHash())) {

            return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                    .body(Map.of("message", "Invalid email or password"));
        }

        return ResponseEntity.ok(
                new AuthResponse(
                        user.getId(),
                        user.getName(),
                        user.getEmail(),
                        user.getRole()
                )
        );
    }
}
