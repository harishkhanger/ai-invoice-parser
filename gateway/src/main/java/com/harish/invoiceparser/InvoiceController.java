package com.harish.invoiceparser;

import org.springframework.http.MediaType;
import org.springframework.http.client.MultipartBodyBuilder;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.reactive.function.BodyInserters;
import org.springframework.web.reactive.function.client.WebClient;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.http.HttpStatus;

import java.io.IOException;

/**
 * REST gateway endpoint. Accepts a PDF upload, validates it, and forwards it to
 * the Python ML service for extraction. Keeps the API tier free of the ML runtime.
 */
@RestController
@RequestMapping("/api/invoices")
public class InvoiceController {

    private final WebClient mlWebClient;

    public InvoiceController(WebClient mlWebClient) {
        this.mlWebClient = mlWebClient;
    }

    @PostMapping(consumes = MediaType.MULTIPART_FORM_DATA_VALUE,
                 produces = MediaType.APPLICATION_JSON_VALUE)
    public String parseInvoice(@RequestParam("file") MultipartFile file) {
        validate(file);

        MultipartBodyBuilder builder = new MultipartBodyBuilder();
        try {
            builder.part("file", file.getBytes())
                    .filename(file.getOriginalFilename() == null ? "upload.pdf" : file.getOriginalFilename())
                    .contentType(MediaType.APPLICATION_PDF);
        } catch (IOException e) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Could not read uploaded file");
        }

        // Forward to the ML service and relay its JSON response.
        return mlWebClient.post()
                .uri("/parse")
                .contentType(MediaType.MULTIPART_FORM_DATA)
                .body(BodyInserters.fromMultipartData(builder.build()))
                .retrieve()
                .bodyToMono(String.class)
                .block();
    }

    private void validate(MultipartFile file) {
        if (file == null || file.isEmpty()) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "File is required");
        }
        String name = file.getOriginalFilename();
        if (name == null || !name.toLowerCase().endsWith(".pdf")) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Only PDF files are supported");
        }
    }
}
