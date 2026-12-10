package com.gigbridge.repository;

import com.gigbridge.entity.SellerSkill;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface SellerSkillRepository extends JpaRepository<SellerSkill, Long> {

    List<SellerSkill> findBySellerProfileId(Long sellerProfileId);

    void deleteBySellerProfileId(Long sellerProfileId);
}