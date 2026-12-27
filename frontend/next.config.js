/** @type {import('next').NextConfig} */
const path = require('path');

// Use empty string for local dev (NEXT_PUBLIC_BASE_PATH=""), otherwise default to production path
const basePath = process.env.NEXT_PUBLIC_BASE_PATH !== undefined
  ? process.env.NEXT_PUBLIC_BASE_PATH
  : "/us/wv-sb392-tax-cut";

const PUBLIC_URL = "https://www.policyengine.org/us/wv-sb392-tax-cut";
const directVisit = [
  { type: "header", key: "x-forwarded-host", value: "wv-sb392-tax-cut\\.vercel\\.app" },
];

const nextConfig = {
  ...(basePath ? { basePath } : {}),
  // Set the output file tracing root to this project's frontend directory
  // to avoid issues with lockfiles in parent directories
  outputFileTracingRoot: path.join(__dirname),
  async redirects() {
    return [
      // Match the host root outside the base path.
      { source: "/", basePath: false, has: directVisit, destination: PUBLIC_URL, permanent: true },
      // Redirect the bare base path without adding a trailing slash.
      { source: "/", has: directVisit, destination: PUBLIC_URL, permanent: true },
      {
        source: "/:path*",
        has: directVisit,
        destination: `${PUBLIC_URL}/:path*`,
        permanent: true,
      },
    ];
  },
};

module.exports = nextConfig;
