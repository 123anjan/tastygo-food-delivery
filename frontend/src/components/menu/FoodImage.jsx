import { useState } from "react";

const FALLBACK_IMAGE = "/images/dishes/x0lk931587671540.jpg";

export default function FoodImage({
  imageUrl,
  fallbackUrl,
  alt,
  className,
  loading,
}) {
  const [usingFallback, setUsingFallback] = useState(false);
  const src = usingFallback
    ? fallbackUrl || FALLBACK_IMAGE
    : imageUrl || fallbackUrl || FALLBACK_IMAGE;

  return (
    <img
      src={src}
      alt={alt}
      className={className}
      loading={loading}
      onError={() => setUsingFallback(true)}
    />
  );
}
