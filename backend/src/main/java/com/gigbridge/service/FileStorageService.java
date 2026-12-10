package com.gigbridge.service;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.io.InputStream;
import java.nio.file.*;
import java.util.Set;
import java.util.UUID;

@Service
public class FileStorageService {

    private static final Set<String> ALLOWED_IMAGE_TYPES = Set.of(
            "image/jpeg",
            "image/png",
            "image/webp"
    );

    private static final Set<String> ALLOWED_VIDEO_TYPES = Set.of(
            "video/mp4",
            "video/webm",
            "video/quicktime"
    );

    private static final long MAX_IMAGE_SIZE = 10 * 1024 * 1024;
    private static final long MAX_VIDEO_SIZE = 100 * 1024 * 1024;

    private final Path storageRoot;

    public FileStorageService(
            @Value("${gigbridge.storage.location}") String storageLocation) {

        this.storageRoot = Paths.get(storageLocation)
                .toAbsolutePath()
                .normalize();

        try {
            Files.createDirectories(storageRoot);
        } catch (IOException e) {
            throw new IllegalStateException(
                    "Could not initialize GigBridge storage", e
            );
        }
    }

    public String storePortfolioFile(MultipartFile file) {

        if (file == null || file.isEmpty()) {
            throw new IllegalArgumentException("Please select a file");
        }

        String contentType = file.getContentType();

        if (contentType == null) {
            throw new IllegalArgumentException("Unknown file type");
        }

        String folder;
        String extension;
        long maxSize;

        if (ALLOWED_IMAGE_TYPES.contains(contentType)) {
            folder = "portfolio/images";
            extension = getImageExtension(contentType);
            maxSize = MAX_IMAGE_SIZE;

        } else if (ALLOWED_VIDEO_TYPES.contains(contentType)) {
            folder = "portfolio/videos";
            extension = getVideoExtension(contentType);
            maxSize = MAX_VIDEO_SIZE;

        } else {
            throw new IllegalArgumentException(
                    "Only JPG, PNG, WEBP, MP4, WEBM and MOV files are allowed"
            );
        }

        if (file.getSize() > maxSize) {
            throw new IllegalArgumentException(
                    "File exceeds the allowed size limit"
            );
        }

        String generatedFilename = UUID.randomUUID() + extension;

        Path targetDirectory = storageRoot.resolve(folder).normalize();

        if (!targetDirectory.startsWith(storageRoot)) {
            throw new IllegalArgumentException("Invalid storage location");
        }

        try {
            Files.createDirectories(targetDirectory);

            Path targetFile = targetDirectory
                    .resolve(generatedFilename)
                    .normalize();

            if (!targetFile.startsWith(targetDirectory)) {
                throw new IllegalArgumentException("Invalid filename");
            }

            try (InputStream inputStream = file.getInputStream()) {
                Files.copy(
                        inputStream,
                        targetFile,
                        StandardCopyOption.REPLACE_EXISTING
                );
            }

            return folder + "/" + generatedFilename;

        } catch (IOException e) {
            throw new IllegalStateException(
                    "Could not store uploaded file", e
            );
        }
    }

    private String getImageExtension(String contentType) {
        return switch (contentType) {
            case "image/jpeg" -> ".jpg";
            case "image/png" -> ".png";
            case "image/webp" -> ".webp";
            default -> throw new IllegalArgumentException("Unsupported image");
        };
    }

    private String getVideoExtension(String contentType) {
        return switch (contentType) {
            case "video/mp4" -> ".mp4";
            case "video/webm" -> ".webm";
            case "video/quicktime" -> ".mov";
            default -> throw new IllegalArgumentException("Unsupported video");
        };
    }
}