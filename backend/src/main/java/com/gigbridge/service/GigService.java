
package com.gigbridge.service;

import com.gigbridge.entity.Gig;
import com.gigbridge.repository.GigRepository;
import com.gigbridge.repository.OrderRepository;

import jakarta.persistence.EntityNotFoundException;

import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class GigService {

    private final GigRepository repository;
    private final OrderRepository orderRepository;

    public GigService(
            GigRepository repository,
            OrderRepository orderRepository) {

        this.repository = repository;
        this.orderRepository = orderRepository;
    }

    // Get all gigs
    public List<Gig> getAllGigs() {
        return repository.findAll();
    }

    // Get a gig by ID
    public Gig getGigById(Long id) {
        return repository.findById(id)
                .orElseThrow(() ->
                        new EntityNotFoundException(
                                "Gig not found with id: " + id
                        ));
    }

    // Create a new gig
    public Gig createGig(Gig gig) {
        return repository.save(gig);
    }

    // Update an existing gig
    public Gig updateGig(Long id, Gig gigDetails) {

        Gig gig = getGigById(id);

        // Keep the original seller ID unchanged.
        gig.setTitle(gigDetails.getTitle());
        gig.setDescription(gigDetails.getDescription());
        gig.setCategory(gigDetails.getCategory());
        gig.setPrice(gigDetails.getPrice());

        return repository.save(gig);
    }

    // Delete a gig only when it has no existing orders
    public void deleteGig(Long id) {

        Gig gig = getGigById(id);

        boolean hasOrders =
                !orderRepository.findByGigId(id).isEmpty();

        if (hasOrders) {
            throw new IllegalStateException(
                    "This gig cannot be deleted because it has existing orders."
            );
        }

        repository.delete(gig);
    }
}
