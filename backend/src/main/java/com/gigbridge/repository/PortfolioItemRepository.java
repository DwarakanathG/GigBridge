package com.gigbridge.repository;

import com.gigbridge.entity.PortfolioItem;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface PortfolioItemRepository
        extends JpaRepository<PortfolioItem, Long> {

    List<PortfolioItem> findBySellerProfileId(Long sellerProfileId);
}