
package com.gigbridge.controller;

import com.gigbridge.entity.SellerProfile;
import com.gigbridge.service.SellerProfileService;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/seller-profiles")
@CrossOrigin(origins = "*")
public class SellerProfileController {

    private final SellerProfileService profileService;

    public SellerProfileController(
            SellerProfileService profileService
    ) {
        this.profileService = profileService;
    }

    // Request body for creating or updating a seller profile
    public record SellerProfileRequest(
            String professionalTitle,
            String description,
            String country,
            String experienceLevel
    ) {}

    // 1. Create or update seller profile
    @PostMapping("/{userId}")
    public ResponseEntity<SellerProfile> saveProfile(
            @PathVariable Long userId,
            @RequestBody SellerProfileRequest request
    ) {

        if (request == null) {
            return ResponseEntity.badRequest().build();
        }

        SellerProfile profile = profileService.saveProfile(
                userId,
                request.professionalTitle(),
                request.description(),
                request.country(),
                request.experienceLevel()
        );

        return ResponseEntity
                .status(HttpStatus.OK)
                .body(profile);
    }

    // 2. Get seller profile
    @GetMapping("/{userId}")
    public ResponseEntity<SellerProfile> getProfile(
            @PathVariable Long userId
    ) {

        return ResponseEntity.ok(
                profileService.getProfile(userId)
        );
    }
}
