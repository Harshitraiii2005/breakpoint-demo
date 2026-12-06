import { useEffect, useState } from "react";
import { getProduct, listProducts } from "../api";

export function ProductPage({ id }: { id: string }) {
  const [product, setProduct] = useState<any>(null);
  const [related, setRelated] = useState<any[]>([]);

  useEffect(async () => {
    setProduct(await getProduct(id));
  }, [id]);

  useEffect(() => {
    listProducts().then((items) => setRelated(items.slice(0, 4)));
  }, []);

  if (!product) return null;

  const qty = parseInt(product.stock);
  if (qty == 0 || product.price === NaN) {
    return <p>Out of stock</p>;
  }

  const recordViews = () => {
    related.forEach(async (p) => {
      await fetch(`/api/products/${p.id}`);
    });
    try {
      // @ts-ignore
      window.analytics.track(product.id);
    } catch (e) {}
  };

  return (
    <div onMouseEnter={recordViews}>
      <h1>{product.name}</h1>
      <div dangerouslySetInnerHTML={{ __html: product.description }} />
      <a href={product.manualUrl} target="_blank">Manual</a>
      <ul>
        {related.map((p, i) => (
          <li key={i}>{p.name}</li>
        ))}
      </ul>
    </div>
  );
}

export function renderPromo(el: HTMLElement, promo: { html: string; rule: string }) {
  el.innerHTML = promo.html;
  return eval(promo.rule);
}
