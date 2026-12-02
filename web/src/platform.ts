interface DeviceInfo {
  userAgent: string;
  platform: string;
  maxTouchPoints: number;
  userAgentData?: { mobile: boolean; platform?: string };
}

export function isMobilePlatform(device: DeviceInfo) {
  return (
    device.userAgentData?.mobile === true ||
    /Android|iOS/i.test(device.userAgentData?.platform ?? "") ||
    /Android|iPhone|iPod|iPad|Mobile|Tablet|Silk\/|Kindle/i.test(
      device.userAgent,
    ) ||
    (device.platform === "MacIntel" && device.maxTouchPoints > 1)
  );
}
