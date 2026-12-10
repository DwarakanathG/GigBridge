
package com.gigbridge.controller;

import com.gigbridge.entity.PortfolioItem;
import com.gigbridge.repository.PortfolioItemRepository;
import com.gigbridge.service.PortfolioMediaService;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.Resource;
import org.springframework.core.io.UrlResource;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.server.ResponseStatusException;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;

@RestController
@RequestMapping("/api/portfolio")
@CrossOrigin(origins = "*")
public class PortfolioMediaController {

    private final PortfolioMediaService mediaService;
    private final PortfolioItemRepository portfolioRepository;

    @Value("${gigbridge.storage.location}")
    private String storageLocation;

    public PortfolioMediaController(
            PortfolioMediaService mediaService,
            PortfolioItemRepository portfolioRepository) {

        this.mediaService = mediaService;
        this.portfolioRepository = portfolioRepository;
    }

    // Upload portfolio image or video
    @PostMapping(
            value = "/{sellerProfileId}/{portfolioItemId}/media",
            consumes = MediaType.MULTIPART_FORM_DATA_VALUE
    )
    public ResponseEntity<PortfolioItem> uploadMedia(
            @PathVariable Long sellerProfileId,
            @PathVariable Long portfolioItemId,
            @RequestParam("file") MultipartFile file) {

        PortfolioItem updatedItem = mediaService.uploadMedia(
                sellerProfileId,
                portfolioItemId,
                file
        );

        return ResponseEntity.ok(updatedItem);
    }

    // Retrieve portfolio image or video
    @GetMapping("/{sellerProfileId}/{portfolioItemId}/media")
    public ResponseEntity<Resource> getPortfolioMedia(
            @PathVariable Long sellerProfileId,
            @PathVariable Long portfolioItemId) {

        PortfolioItem item = portfolioRepository
                .findById(portfolioItemId)
                .orElseThrow(() -> new ResponseStatusException(
                        HttpStatus.NOT_FOUND,
                        "Portfolio item not found"
                ));

        // Verify that the portfolio item belongs to this seller
        if (!sellerProfileId.equals(item.getSellerProfileId())) {
            throw new ResponseStatusException(
                    HttpStatus.FORBIDDEN,
                    "Portfolio item does not belong to this seller"
            );
        }

        if (item.getMediaPath() == null || item.getMediaPath().isBlank()) {
            throw new ResponseStatusException(
                    HttpStatus.NOT_FOUND,
                    "No media uploaded for this portfolio item"
            );
        }

        try {
            Path root = Paths.get(storageLocation)
                    .toAbsolutePath()
                    .normalize();

            Path filePath = root.resolve(item.getMediaPath())
                    .normalize();

            // Prevent access to files outside the upload directory
            if (!filePath.startsWith(root)) {
                throw new ResponseStatusException(
                        HttpStatus.BAD_REQUEST,
                        "Invalid file path"
                );
            }

            Resource resource = new UrlResource(filePath.toUri());

            if (!resource.exists() || !resource.isReadable()) {
                throw new ResponseStatusException(
                        HttpStatus.NOT_FOUND,
                        "Media file not found"
                );
            }

            String contentType = Files.probeContentType(filePath);

            MediaType mediaType = contentType != null
                    ? MediaType.parseMediaType(contentType)
                    : MediaType.APPLICATION_OCTET_STREAM;

            return ResponseEntity.ok()
                    .contentType(mediaType)
                    .header(
                            HttpHeaders.CONTENT_DISPOSITION,
                            "inline; filename=\"" +
                                    filePath.getFileName() + "\""
                    )
                    .body(resource);

        } catch (IOException e) {
            throw new ResponseStatusException(
                    HttpStatus.INTERNAL_SERVER_ERROR,
                    "Could not read media file"
            );
        }
    }
}
