// GET /api/reviews: WAX's Google rating, review count and recent reviews, from the Google Places API (New).
//
// Environment variables (Vercel > Project > Settings > Environment Variables):
//   GOOGLE_PLACES_API_KEY  Google Cloud API key with "Places API (New)" enabled
//   GOOGLE_PLACE_ID        optional; WAX's place ID. Without it the place is looked up by name and address.
//
// Google returns at most 5 reviews. Vercel's CDN caches the answer for 6 hours, so the Places API is
// called a few times a day at most. Until the key is set it answers 503 and the page keeps its
// built-in reviews strip.

const QUERY = 'WAX Smash Burgers, 11321 National Blvd, Los Angeles, CA 90064';
const FIELDS = 'id,rating,userRatingCount,googleMapsUri,reviews';
const MIN_STARS = 4;

let placeId = process.env.GOOGLE_PLACE_ID || '';

async function places(url, key, init = {}) {
  const r = await fetch(url, {
    ...init,
    headers: { 'X-Goog-Api-Key': key, 'Content-Type': 'application/json', ...init.headers },
  });
  if (!r.ok) throw new Error(`Places ${r.status}: ${(await r.text()).slice(0, 200)}`);
  return r.json();
}

async function findPlaceId(key) {
  const d = await places('https://places.googleapis.com/v1/places:searchText', key, {
    method: 'POST',
    headers: { 'X-Goog-FieldMask': 'places.id' },
    body: JSON.stringify({ textQuery: QUERY, maxResultCount: 1 }),
  });
  const id = d.places?.[0]?.id;
  if (!id) throw new Error('Place not found');
  return id;
}

export default async function handler(req, res) {
  if (req.method !== 'GET') {
    res.setHeader('Allow', 'GET');
    return res.status(405).json({ error: 'Use GET.' });
  }
  const key = process.env.GOOGLE_PLACES_API_KEY;
  if (!key) return res.status(503).json({ error: 'Reviews are not set up.' });

  try {
    if (!placeId) placeId = await findPlaceId(key);
    const p = await places(`https://places.googleapis.com/v1/places/${placeId}?languageCode=en`, key, {
      headers: { 'X-Goog-FieldMask': FIELDS },
    });
    const reviews = (p.reviews || [])
      .map((r) => ({
        rating: r.rating,
        text: (r.text?.text || r.originalText?.text || '').trim(),
        author: r.authorAttribution?.displayName || 'Google user',
        authorUrl: r.authorAttribution?.uri || '',
        when: r.relativePublishTimeDescription || '',
      }))
      .filter((r) => r.text && r.rating >= MIN_STARS);

    res.setHeader('Cache-Control', 'public, s-maxage=21600, stale-while-revalidate=86400');
    return res.status(200).json({
      rating: p.rating || null,
      count: p.userRatingCount || 0,
      url: p.googleMapsUri || '',
      writeUrl: `https://search.google.com/local/writereview?placeid=${encodeURIComponent(p.id || placeId)}`,
      reviews,
    });
  } catch (e) {
    console.error('reviews', e.message);
    res.setHeader('Cache-Control', 'public, s-maxage=300');
    return res.status(502).json({ error: "Couldn't load reviews." });
  }
}
