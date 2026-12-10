
package com.gigbridge.service;

import com.gigbridge.entity.SellerProfile;
import com.gigbridge.entity.User;
import com.gigbridge.repository.SellerProfileRepository;
import com.gigbridge.repository.UserRepository;

import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

@Service
public class SellerProfileService {

    private final SellerProfileRepository profileRepository;
    private final UserRepository userRepository;

    public SellerProfileService(
            SellerProfileRepository profileRepository,
            UserRepository userRepository
    ) {
        this.profileRepository = profileRepository;
        this.userRepository = userRepository;
    }

    // Create or update a seller profile
    @Transactional
    public SellerProfile saveProfile(
            Long userId,
            String professionalTitle,
            String description,
            String country,
            String experienceLevel
    ) {

        // 1. Validate seller account
        User user = userRepository.findById(userId)
                .orElseThrow(() ->
                        new ResponseStatusException(
                                HttpStatus.NOT_FOUND,
                                "User account not found"
                        )
                );

        // 2. Verify seller role
        if (!"SELLER".equals(user.getRole())) {
            throw new ResponseStatusException(
                    HttpStatus.FORBIDDEN,
                    "Only sellers can create professional profiles"
            );
        }

        // 3. Validate professional title
        if (professionalTitle == null ||
                professionalTitle.isBlank()) {
            throw new ResponseStatusException(
                    HttpStatus.BAD_REQUEST,
                    "Professional title is required"
            );
        }

        if (professionalTitle.length() > 120) {
            throw new ResponseStatusException(
                    HttpStatus.BAD_REQUEST,
                    "Professional title cannot exceed 120 characters"
            );
        }

        // 4. Validate description length
        if (description != null && description.length() > 2000) {
            throw new ResponseStatusException(
                    HttpStatus.BAD_REQUEST,
                    "Description cannot exceed 2000 characters"
            );
        }

        // 5. Find existing profile or create a new one
        SellerProfile profile = profileRepository
                .findByUserId(userId)
                .orElseGet(SellerProfile::new);

        // 6. Update profile information
        profile.setUserId(userId);
        profile.setProfessionalTitle(professionalTitle.trim());
        profile.setDescription(description);
        profile.setCountry(country);
        profile.setExperienceLevel(experienceLevel);

        // 7. Save profile
        return profileRepository.save(profile);
    }

    // Retrieve a seller profile
    @Transactional(readOnly = true)
    public SellerProfile getProfile(Long userId) {

        return profileRepository.findByUserId(userId)
                .orElseThrow(() ->
                        new ResponseStatusException(
                                HttpStatus.NOT_FOUND,
                                "Seller profile not found"
                        )
                );
    }
}
