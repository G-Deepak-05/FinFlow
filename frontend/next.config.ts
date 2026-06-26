import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  async rewrites() {
    return [
      {
        source: '/api/v1/:path*',
        destination: 'http://gateway:80/api/v1/:path*',
      },
    ];
  },
};

export default nextConfig;
