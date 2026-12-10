package com.gigbridge.controller;

import com.gigbridge.entity.SellerSkill;
import com.gigbridge.service.SellerSkillService;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/seller-skills")
@CrossOrigin(origins = "*")
public class SellerSkillController {

    private final SellerSkillService skillService;

    public SellerSkillController(SellerSkillService skillService) {
        this.skillService = skillService;
    }

    public record SkillRequest(
            String skillName,
            String proficiencyLevel
    ) {}

    // Add a skill
    @PostMapping("/{sellerProfileId}")
    public ResponseEntity<SellerSkill> addSkill(
            @PathVariable Long sellerProfileId,
            @RequestBody SkillRequest request) {

        SellerSkill skill = skillService.addSkill(
                sellerProfileId,
                request.skillName(),
                request.proficiencyLevel()
        );

        return ResponseEntity.status(HttpStatus.CREATED).body(skill);
    }

    // Get all skills for a seller
    @GetMapping("/{sellerProfileId}")
    public ResponseEntity<List<SellerSkill>> getSkills(
            @PathVariable Long sellerProfileId) {

        return ResponseEntity.ok(
                skillService.getSkills(sellerProfileId)
        );
    }

    // Delete a skill
    @DeleteMapping("/{skillId}")
    public ResponseEntity<Void> deleteSkill(
            @PathVariable Long skillId,
            @RequestParam Long sellerProfileId) {

        skillService.deleteSkill(skillId, sellerProfileId);

        return ResponseEntity.noContent().build();
    }
}