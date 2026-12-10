
package com.gigbridge.service;

import com.gigbridge.entity.Gig;
import com.gigbridge.entity.Order;
import com.gigbridge.entity.User;
import com.gigbridge.repository.GigRepository;
import com.gigbridge.repository.OrderRepository;
import com.gigbridge.repository.UserRepository;

import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;
import java.util.Locale;

@Service
public class OrderService {

    private final OrderRepository orderRepository;
    private final GigRepository gigRepository;
    private final UserRepository userRepository;

    public OrderService(
            OrderRepository orderRepository,
            GigRepository gigRepository,
            UserRepository userRepository
    ) {
        this.orderRepository = orderRepository;
        this.gigRepository = gigRepository;
        this.userRepository = userRepository;
    }
    

    @Transactional
    public Order createOrder(Long gigId, Long buyerId) {

        Gig gig = gigRepository.findById(gigId)
                .orElseThrow(() ->
                        new ResponseStatusException(
                                HttpStatus.NOT_FOUND,
                                "Gig not found"
                        )
                );

        User buyer = userRepository.findById(buyerId)
                .orElseThrow(() ->
                        new ResponseStatusException(
                                HttpStatus.NOT_FOUND,
                                "Buyer account not found"
                        )
                );

        if (!"BUYER".equals(buyer.getRole())) {
            throw new ResponseStatusException(
                    HttpStatus.FORBIDDEN,
                    "Only buyers can place orders"
            );
        }

        User seller = userRepository.findById(gig.getSellerId())
                .orElseThrow(() ->
                        new ResponseStatusException(
                                HttpStatus.NOT_FOUND,
                                "Seller account not found"
                        )
                );

        if (!"SELLER".equals(seller.getRole())) {
            throw new ResponseStatusException(
                    HttpStatus.BAD_REQUEST,
                    "This gig does not belong to a seller"
            );
        }

        if (buyer.getId().equals(seller.getId())) {
            throw new ResponseStatusException(
                    HttpStatus.BAD_REQUEST,
                    "You cannot order your own gig"
            );
        }

        Order order = new Order(
                gig.getId(),
                buyer.getId(),
                seller.getId(),
                gig.getPrice()
        );

        return orderRepository.save(order);
    }

    @Transactional(readOnly = true)
    public List<Order> getBuyerOrders(Long buyerId) {
        return orderRepository.findByBuyerId(buyerId);
    }

    @Transactional(readOnly = true)
    public List<Order> getSellerOrders(Long sellerId) {
        return orderRepository.findBySellerId(sellerId);
    }

    // Update order status
    @Transactional
    public Order updateOrderStatus(
            Long orderId,
            Long sellerId,
            String newStatus
    ) {

        // 1. Find the order
        Order order = orderRepository.findById(orderId)
                .orElseThrow(() ->
                        new ResponseStatusException(
                                HttpStatus.NOT_FOUND,
                                "Order not found"
                        )
                );

        // 2. Verify seller exists
        User seller = userRepository.findById(sellerId)
                .orElseThrow(() ->
                        new ResponseStatusException(
                                HttpStatus.NOT_FOUND,
                                "Seller account not found"
                        )
                );

        // 3. Verify seller role
        if (!"SELLER".equals(seller.getRole())) {
            throw new ResponseStatusException(
                    HttpStatus.FORBIDDEN,
                    "Only sellers can update order status"
            );
        }

        // 4. Verify order ownership
        if (!order.getSellerId().equals(sellerId)) {
            throw new ResponseStatusException(
                    HttpStatus.FORBIDDEN,
                    "You cannot update another seller's order"
            );
        }

        // 5. Validate requested status
        if (newStatus == null || newStatus.isBlank()) {
            throw new ResponseStatusException(
                    HttpStatus.BAD_REQUEST,
                    "Status is required"
            );
        }

        newStatus = newStatus.trim().toUpperCase(Locale.ROOT);

        // 6. Validate status transition
        if ("PENDING".equals(order.getStatus())) {

            if (!"IN_PROGRESS".equals(newStatus)) {
                throw new ResponseStatusException(
                        HttpStatus.BAD_REQUEST,
                        "A pending order can only move to IN_PROGRESS"
                );
            }

        } else if ("IN_PROGRESS".equals(order.getStatus())) {

            if (!"COMPLETED".equals(newStatus)) {
                throw new ResponseStatusException(
                        HttpStatus.BAD_REQUEST,
                        "An in-progress order can only move to COMPLETED"
                );
            }

        } else {
            throw new ResponseStatusException(
                    HttpStatus.BAD_REQUEST,
                    "This order cannot be updated further"
            );
        }

        // 7. Save updated status
        order.setStatus(newStatus);

        return orderRepository.save(order);
    }
}