package com.gigbridge.entity;

import jakarta.persistence.*;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

import java.time.LocalDateTime;

@Entity
@Table(name = "portfolio_items")
public class PortfolioItem {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "seller_profile_id", nullable = false)
    private Long sellerProfileId;

    @NotBlank(message = "Project title is required")
    @Size(max = 150)
    @Column(nullable = false, length = 150)
    private String title;

    @Size(max = 2000)
    @Column(length = 2000)
    private String description;

    @Column(length = 100)
    private String category;

    @Column(length = 500)
    private String mediaPath;

    @Column(length = 500)
    private String projectUrl;

    @Column(nullable = false, updatable = false)
    private LocalDateTime createdAt;

    public PortfolioItem() {}

    public PortfolioItem(
            Long sellerProfileId,
            String title,
            String description,
            String category,
            String mediaPath,
            String projectUrl) {

        this.sellerProfileId = sellerProfileId;
        this.title = title;
        this.description = description;
        this.category = category;
        this.mediaPath = mediaPath;
        this.projectUrl = projectUrl;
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

    public String getTitle() {
        return title;
    }

    public void setTitle(String title) {
        this.title = title;
    }

    public String getDescription() {
        return description;
    }

    public void setDescription(String description) {
        this.description = description;
    }

    public String getCategory() {
        return category;
    }

    public void setCategory(String category) {
        this.category = category;
    }

    public String getMediaPath() {
        return mediaPath;
    }

    public void setMediaPath(String mediaPath) {
        this.mediaPath = mediaPath;
    }

    public String getProjectUrl() {
        return projectUrl;
    }

    public void setProjectUrl(String projectUrl) {
        this.projectUrl = projectUrl;
    }

    public LocalDateTime getCreatedAt() {
        return createdAt;
    }
}