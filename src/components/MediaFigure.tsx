import { useState } from 'react';
import { Maximize2, ImageOff } from 'lucide-react';

interface MediaFigureProps {
  src: string;
  alt: string;
  caption: string;
  aspectClass?: string;
  onExpand: (image: { src: string; alt: string; caption: string }) => void;
}

export function MediaFigure({
  src,
  alt,
  caption,
  aspectClass = 'aspect-video',
  onExpand,
}: MediaFigureProps) {
  const [hasError, setHasError] = useState(false);

  return (
    <figure className="my-8">
      <div className="group relative overflow-hidden rounded-xl border border-stone-200 bg-stone-100">
        {hasError ? (
          <div
            className={`${aspectClass} flex flex-col items-center justify-center gap-3 bg-gradient-to-br from-stone-100 via-stone-50 to-stone-200 px-6 text-center text-stone-500`}
          >
            <ImageOff className="h-7 w-7 text-stone-400" aria-hidden="true" />
            <p className="max-w-md text-sm font-medium text-stone-700">{alt}</p>
          </div>
        ) : (
          <button
            type="button"
            onClick={() => onExpand({ src, alt, caption })}
            className="block w-full cursor-zoom-in text-left focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600"
            aria-label={`Ampliar imagen: ${alt}`}
          >
            <img
              src={src}
              alt={alt}
              referrerPolicy="no-referrer"
              onError={() => setHasError(true)}
              className={`${aspectClass} w-full object-cover transition-transform duration-300 ease-out group-hover:scale-[1.015]`}
            />
            <span className="pointer-events-none absolute right-3 bottom-3 inline-flex items-center gap-1.5 rounded-md bg-stone-900/75 px-2.5 py-1.5 text-xs font-medium text-white opacity-0 backdrop-blur-sm transition-opacity duration-200 group-hover:opacity-100">
              <Maximize2 className="h-3.5 w-3.5" aria-hidden="true" />
              Ampliar
            </span>
          </button>
        )}
      </div>
      <figcaption className="mt-3 text-xs leading-relaxed text-stone-500">
        {caption}
      </figcaption>
    </figure>
  );
}
