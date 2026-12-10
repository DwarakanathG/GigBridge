package com.gigbridge;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.gigbridge.entity.Gig;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

import java.math.BigDecimal;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@SpringBootTest
@AutoConfigureMockMvc
class GigControllerIntegrationTest {

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private ObjectMapper objectMapper;

    @Test
    void shouldCreateGigAndFetchIt() throws Exception {
        Gig gig = new Gig();
        gig.setSellerId(42L);
        gig.setTitle("UI Design Sprint");
        gig.setDescription("Build a polished landing page in 3 days.");
        gig.setCategory("Design");
        gig.setPrice(new BigDecimal("350.00"));

        String response = mockMvc.perform(post("/api/gigs")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(gig)))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.title").value("UI Design Sprint"))
                .andExpect(jsonPath("$.price").value(350.00))
                .andReturn()
                .getResponse()
                .getContentAsString();

        Long gigId = objectMapper.readTree(response).get("id").asLong();

        mockMvc.perform(get("/api/gigs/{id}", gigId))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.sellerId").value(42));
    }
}
