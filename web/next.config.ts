import type { NextConfig } from "next";

// A plain static site. The API server hands it out, so the whole product is one address.
const nextConfig: NextConfig = { reactStrictMode: true, output: "export", trailingSlash: true };

export default nextConfig;
