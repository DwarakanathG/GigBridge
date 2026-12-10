package com.gigbridge.service;

import com.gigbridge.entity.PortfolioItem;
import com.gigbridge.repository.PortfolioItemRepository;
import com.gigbridge.repository.SellerProfileRepository;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;

@Service
public class PortfolioItemService {

    private final PortfolioItemRepository portfolioRepository;
    private final SellerProfileRepository profileRepository;

    public PortfolioItemService(
            PortfolioItemRepository portfolioRepository,
            SellerProfileRepository profileRepository) {
        this.portfolioRepository = portfolioRepository;
        this.profileRepository = profileRepository;
    }

    public PortfolioItem addPortfolioItem(
            Long sellerProfileId,
            String title,
            String description,
            String category,
            String mediaPath,
            String projectUrl) {

        if (!profileRepository.existsById(sellerProfileId)) {
            throw new ResponseStatusException(
                    HttpStatus.NOT_FOUND,
                    "Seller profile not found"
            );
        }

        if (title == null || title.isBlank()) {
            throw new ResponseStatusException(
                    HttpStatus.BAD_REQUEST,
                    "Project title is required"
            );
        }

        if (title.length() > 150) {
            throw new ResponseStatusException(
                    HttpStatus.BAD_REQUEST,
                    "Project title cannot exceed 150 characters"
            );
        }

        PortfolioItem item = new PortfolioItem(
                sellerProfileId,
                title.trim(),
                description,
                category,
                mediaPath,
                projectUrl
        );

        return portfolioRepository.save(item);
    }

    public List<PortfolioItem> getPortfolio(Long sellerProfileId) {

        if (!profileRepository.existsById(sellerProfileId)) {
            throw new ResponseStatusException(
                    HttpStatus.NOT_FOUND,
                    "Seller profile not found"
            );
        }

        return portfolioRepository.findBySellerProfileId(sellerProfileId);
    }

    public void deletePortfolioItem(Long itemId, Long sellerProfileId) {

        PortfolioItem item = portfolioRepository.findById(itemId)
                .orElseThrow(() -> new ResponseStatusException(
                        HttpStatus.NOT_FOUND,
                        "Portfolio item not found"
                ));

        if (!item.getSellerProfileId().equals(sellerProfileId)) {
            throw new ResponseStatusException(
                    HttpStatus.FORBIDDEN,
                    "You cannot delete another seller's portfolio item"
            );
        }

        portfolioRepository.delete(item);
    }
}