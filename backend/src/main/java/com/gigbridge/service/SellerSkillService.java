package com.gigbridge.service;

import com.gigbridge.entity.SellerSkill;
import com.gigbridge.repository.SellerProfileRepository;
import com.gigbridge.repository.SellerSkillRepository;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;

@Service
public class SellerSkillService {

    private final SellerSkillRepository skillRepository;
    private final SellerProfileRepository profileRepository;

    public SellerSkillService(
            SellerSkillRepository skillRepository,
            SellerProfileRepository profileRepository) {
        this.skillRepository = skillRepository;
        this.profileRepository = profileRepository;
    }

    public SellerSkill addSkill(
            Long sellerProfileId,
            String skillName,
            String proficiencyLevel) {

        if (!profileRepository.existsById(sellerProfileId)) {
            throw new ResponseStatusException(
                    HttpStatus.NOT_FOUND,
                    "Seller profile not found"
            );
        }

        if (skillName == null || skillName.isBlank()) {
            throw new ResponseStatusException(
                    HttpStatus.BAD_REQUEST,
                    "Skill name is required"
            );
        }

        if (skillName.length() > 100) {
            throw new ResponseStatusException(
                    HttpStatus.BAD_REQUEST,
                    "Skill name cannot exceed 100 characters"
            );
        }

        SellerSkill skill = new SellerSkill(
                sellerProfileId,
                skillName.trim(),
                proficiencyLevel
        );

        return skillRepository.save(skill);
    }

    public List<SellerSkill> getSkills(Long sellerProfileId) {

        if (!profileRepository.existsById(sellerProfileId)) {
            throw new ResponseStatusException(
                    HttpStatus.NOT_FOUND,
                    "Seller profile not found"
            );
        }

        return skillRepository.findBySellerProfileId(sellerProfileId);
    }

    public void deleteSkill(Long skillId, Long sellerProfileId) {

        SellerSkill skill = skillRepository.findById(skillId)
                .orElseThrow(() -> new ResponseStatusException(
                        HttpStatus.NOT_FOUND,
                        "Skill not found"
                ));

        if (!skill.getSellerProfileId().equals(sellerProfileId)) {
            throw new ResponseStatusException(
                    HttpStatus.FORBIDDEN,
                    "You cannot delete another seller's skill"
            );
        }

        skillRepository.delete(skill);
    }
}