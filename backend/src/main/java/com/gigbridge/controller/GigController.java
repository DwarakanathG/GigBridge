
package com.gigbridge.controller;

import com.gigbridge.entity.Gig;
import com.gigbridge.service.GigService;

import jakarta.persistence.EntityNotFoundException;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/gigs")
public class GigController {

    private final GigService gigService;

    public GigController(GigService gigService) {
        this.gigService = gigService;
    }

    // Get all gigs
    @GetMapping
    public ResponseEntity<List<Gig>> getAllGigs() {

        return ResponseEntity.ok(
                gigService.getAllGigs()
        );
    }

    // Create a gig
    @PostMapping
    public ResponseEntity<Gig> createGig(
            @RequestBody Gig gig) {

        Gig savedGig = gigService.createGig(gig);

        return ResponseEntity
                .status(HttpStatus.CREATED)
                .body(savedGig);
    }

    // Get a gig by ID
    @GetMapping("/{id}")
    public ResponseEntity<Gig> getGig(
            @PathVariable Long id) {

        return ResponseEntity.ok(
                gigService.getGigById(id)
        );
    }

    // Update a gig
    @PutMapping("/{id}")
    public ResponseEntity<?> updateGig(
            @PathVariable Long id,
            @RequestBody Gig gigDetails) {

        try {
            Gig updatedGig =
                    gigService.updateGig(id, gigDetails);

            return ResponseEntity.ok(updatedGig);

        } catch (EntityNotFoundException error) {

            return ResponseEntity
                    .status(HttpStatus.NOT_FOUND)
                    .body(error.getMessage());
        }
    }

    // Delete a gig
    @DeleteMapping("/{id}")
    public ResponseEntity<?> deleteGig(
            @PathVariable Long id) {

        try {
            gigService.deleteGig(id);

            return ResponseEntity.noContent().build();

        } catch (EntityNotFoundException error) {

            return ResponseEntity
                    .status(HttpStatus.NOT_FOUND)
                    .body(error.getMessage());

        } catch (IllegalStateException error) {

            return ResponseEntity
                    .status(HttpStatus.CONFLICT)
                    .body(error.getMessage());
        }
    }
}
