# Governable Community

## Project Purpose

This project aims to develop a **community service with high governability by operating AI-powered bots**.

By incorporating AI bots for operation, moderation, and administrative support, we aim to build a community foundation that can more easily maintain order and health as it grows.

## Current Data Structure (`src` app)

The following models form the basic structure of the community:

- `Organization`: A unit such as an organization or group within the community
- `Channel`: A communication channel created within an organization
- `Message`: A message posted to a channel

## Bot Naming and Design Policy

- **Internal name**: In the design, including model names, use the generic name **`Bot`** so that it can easily be extended to other roles (moderation, discussion summarization, guidance, etc.).
- **Display name in the service/UI**: Use **`ModBot`** as the default name, as it conveys its role intuitively without feeling intimidating to general members. Each `Organization` can customize the display name (for example, to `Governor`) according to its operating policy.
