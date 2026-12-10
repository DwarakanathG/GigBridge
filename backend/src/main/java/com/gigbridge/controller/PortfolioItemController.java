package com.gigbridge.controller;

import com.gigbridge.entity.PortfolioItem;
import com.gigbridge.service.PortfolioItemService;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/portfolio")
@CrossOrigin(origins = "*")
public class PortfolioItemController {

    private final PortfolioItemService portfolioService;

    public PortfolioItemController(PortfolioItemService portfolioService) {
        this.portfolioService = portfolioService;
    }

    public record PortfolioRequest(
            String title,
            String description,
            String category,
            String mediaPath,
            String projectUrl
    ) {}

    // Add a portfolio project
    @PostMapping("/{sellerProfileId}")
    public ResponseEntity<PortfolioItem> addPortfolioItem(
            @PathVariable Long sellerProfileId,
            @RequestBody PortfolioRequest request) {

        PortfolioItem item = portfolioService.addPortfolioItem(
                sellerProfileId,
                request.title(),
                request.description(),
                request.category(),
                request.mediaPath(),
                request.projectUrl()
        );

        return ResponseEntity.status(HttpStatus.CREATED).body(item);
    }

    // Get all portfolio projects for a seller
    @GetMapping("/{sellerProfileId}")
    public ResponseEntity<List<PortfolioItem>> getPortfolio(
            @PathVariable Long sellerProfileId) {

        return ResponseEntity.ok(
                portfolioService.getPortfolio(sellerProfileId)
        );
    }

    // Delete a portfolio project
    @DeleteMapping("/{itemId}")
    public ResponseEntity<Void> deletePortfolioItem(
            @PathVariable Long itemId,
            @RequestParam Long sellerProfileId) {

        portfolioService.deletePortfolioItem(itemId, sellerProfileId);

        return ResponseEntity.noContent().build();
    }
}