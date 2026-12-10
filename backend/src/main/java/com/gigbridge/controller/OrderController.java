
package com.gigbridge.controller;

import com.gigbridge.entity.Order;
import com.gigbridge.service.OrderService;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/orders")
@CrossOrigin(origins = "*")
public class OrderController {

    private final OrderService orderService;

    public OrderController(OrderService orderService) {
        this.orderService = orderService;
    }

    // Request body for placing an order
    public record CreateOrderRequest(
            Long gigId,
            Long buyerId
    ) {}

    // Request body for updating order status
    public record UpdateOrderStatusRequest(
            Long sellerId,
            String status
    ) {}

    // 1. Place a new order
    @PostMapping
    public ResponseEntity<Order> createOrder(
            @RequestBody CreateOrderRequest request
    ) {

        if (request.gigId() == null || request.buyerId() == null) {
            return ResponseEntity.badRequest().build();
        }

        Order order = orderService.createOrder(
                request.gigId(),
                request.buyerId()
        );

        return ResponseEntity
                .status(HttpStatus.CREATED)
                .body(order);
    }

    // 2. Get orders placed by a buyer
    @GetMapping("/buyer/{buyerId}")
    public ResponseEntity<List<Order>> getBuyerOrders(
            @PathVariable Long buyerId
    ) {

        return ResponseEntity.ok(
                orderService.getBuyerOrders(buyerId)
        );
    }

    // 3. Get orders received by a seller
    @GetMapping("/seller/{sellerId}")
    public ResponseEntity<List<Order>> getSellerOrders(
            @PathVariable Long sellerId
    ) {

        return ResponseEntity.ok(
                orderService.getSellerOrders(sellerId)
        );
    }

    // 4. Update order status
    @PutMapping("/{orderId}/status")
    public ResponseEntity<Order> updateOrderStatus(
            @PathVariable Long orderId,
            @RequestBody UpdateOrderStatusRequest request
    ) {

        if (request.sellerId() == null ||
                request.status() == null ||
                request.status().isBlank()) {
            return ResponseEntity.badRequest().build();
        }

        Order updatedOrder = orderService.updateOrderStatus(
                orderId,
                request.sellerId(),
                request.status()
        );

        return ResponseEntity.ok(updatedOrder);
    }
}
