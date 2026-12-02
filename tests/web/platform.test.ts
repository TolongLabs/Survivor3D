import { expect, test } from "bun:test";
import { isMobilePlatform } from "../../web/src/platform";

test("phones, Android tablets and desktop-mode iPads see the unsupported screen", () => {
  for (const [userAgent, platform, maxTouchPoints] of [
    ["iPhone Mobile Safari", "iPhone", 5],
    ["Android Chrome", "Linux armv8", 5],
    ["Macintosh Safari", "MacIntel", 5],
    ["Silk/87", "Linux", 0],
  ] as const)
    expect(isMobilePlatform({ userAgent, platform, maxTouchPoints })).toBe(
      true,
    );
  expect(
    isMobilePlatform({
      userAgent: "",
      platform: "",
      maxTouchPoints: 0,
      userAgentData: { mobile: true },
    }),
  ).toBe(true);
});
test("touch-capable Windows laptops, Macs and Linux desktops can play", () => {
  for (const platform of ["Win32", "MacIntel", "Linux x86_64"])
    expect(
      isMobilePlatform({
        userAgent: "Mozilla/5.0",
        platform,
        maxTouchPoints: platform === "Win32" ? 10 : 0,
      }),
    ).toBe(false);
});
