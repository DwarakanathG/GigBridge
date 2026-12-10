package com.gigbridge.entity;

import jakarta.persistence.*;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import java.time.LocalDateTime;

@Entity
@Table(name = "seller_skills")
public class SellerSkill {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "seller_profile_id", nullable = false)
    private Long sellerProfileId;

    @NotBlank(message = "Skill name is required")
    @Size(max = 100)
    @Column(nullable = false, length = 100)
    private String skillName;

    @Column(length = 50)
    private String proficiencyLevel;

    @Column(nullable = false, updatable = false)
    private LocalDateTime createdAt;

    public SellerSkill() {}

    public SellerSkill(Long sellerProfileId, String skillName, String proficiencyLevel) {
        this.sellerProfileId = sellerProfileId;
        this.skillName = skillName;
        this.proficiencyLevel = proficiencyLevel;
    }

    @PrePersist
    protected void onCreate() {
        createdAt = LocalDateTime.now();
    }

    public Long getId() {
        return id;
    }

    public Long getSellerProfileId() {
        return sellerProfileId;
    }

    public void setSellerProfileId(Long sellerProfileId) {
        this.sellerProfileId = sellerProfileId;
    }

    public String getSkillName() {
        return skillName;
    }

    public void setSkillName(String skillName) {
        this.skillName = skillName;
    }

    public String getProficiencyLevel() {
        return proficiencyLevel;
    }

    public void setProficiencyLevel(String proficiencyLevel) {
        this.proficiencyLevel = proficiencyLevel;
    }

    public LocalDateTime getCreatedAt() {
        return createdAt;
    }
}