package com.harish.invoiceparser;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.reactive.function.client.WebClient;

@Configuration
public class MlClientConfig {

    @Bean
    public WebClient mlWebClient(@Value("${ml.service.url}") String mlServiceUrl) {
        // Allow large in-memory buffers for the JSON response.
        return WebClient.builder()
                .baseUrl(mlServiceUrl)
                .codecs(c -> c.defaultCodecs().maxInMemorySize(4 * 1024 * 1024))
                .build();
    }
}
