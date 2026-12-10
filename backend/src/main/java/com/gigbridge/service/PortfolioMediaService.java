package com.gigbridge.service;

import com.gigbridge.entity.PortfolioItem;
import com.gigbridge.repository.PortfolioItemRepository;
import com.gigbridge.repository.SellerProfileRepository;

import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.server.ResponseStatusException;

@Service
public class PortfolioMediaService {

    private final PortfolioItemRepository portfolioRepository;
    private final SellerProfileRepository profileRepository;
    private final FileStorageService fileStorageService;

    public PortfolioMediaService(
            PortfolioItemRepository portfolioRepository,
            SellerProfileRepository profileRepository,
            FileStorageService fileStorageService) {

        this.portfolioRepository = portfolioRepository;
        this.profileRepository = profileRepository;
        this.fileStorageService = fileStorageService;
    }

    public PortfolioItem uploadMedia(
            Long sellerProfileId,
            Long portfolioItemId,
            MultipartFile file) {

        if (!profileRepository.existsById(sellerProfileId)) {
            throw new ResponseStatusException(
                    HttpStatus.NOT_FOUND,
                    "Seller profile not found"
            );
        }

        PortfolioItem item = portfolioRepository.findById(portfolioItemId)
                .orElseThrow(() -> new ResponseStatusException(
                        HttpStatus.NOT_FOUND,
                        "Portfolio item not found"
                ));

        if (!item.getSellerProfileId().equals(sellerProfileId)) {
            throw new ResponseStatusException(
                    HttpStatus.FORBIDDEN,
                    "You cannot upload media to another seller's project"
            );
        }

        String mediaPath = fileStorageService.storePortfolioFile(file);

        item.setMediaPath(mediaPath);

        return portfolioRepository.save(item);
    }
}