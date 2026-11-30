import { createRequire } from "node:module";
import { expect, it } from "vitest";

const config = createRequire(__filename)("../next.config.js");

it("permanently redirects direct visits to the corresponding PolicyEngine URL", async () => {
  const destination = "https://www.policyengine.org/us/wv-sb392-tax-cut";
  const directVisit = {
    has: [
      {
        type: "header",
        key: "x-forwarded-host",
        value: "wv-sb392-tax-cut\\.vercel\\.app",
      },
    ],
    permanent: true,
  };

  expect(await config.redirects()).toEqual([
    { ...directVisit, source: "/", basePath: false, destination },
    { ...directVisit, source: "/", destination },
    {
      ...directVisit,
      source: "/:path*",
      destination: `${destination}/:path*`,
    },
  ]);
});
