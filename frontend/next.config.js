/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  pageExtensions: ['ts', 'tsx', 'js', 'jsx', 'md', 'mdx'],
  webpack: (config) => {
    config.experiments = { ...config.experiments, topLevelAwait: true }
    // Ignore test files during Next.js build
    config.module.rules.push({
      test: /tests\/.*\.ts$/,
      use: 'null-loader',
    })
    return config
  },
  async rewrites() {
    return [
      {
        source: '/api/:path*',
        destination: 'http://localhost:8000/api/:path*',
      },
    ]
  },
}

module.exports = nextConfig
