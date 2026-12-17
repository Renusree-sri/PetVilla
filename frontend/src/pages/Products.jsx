
import { useEffect, useState } from 'react'
import { BASE_URL } from '../api'

function Products() {
  const [products, setProducts] = useState([])
  const [page, setPage] = useState(1)
  const [nextPage, setNextPage] = useState(null)
  const [previousPage, setPreviousPage] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const fetchProducts = async () => {
      try {
        setLoading(true)
        setError('')

        const response = await fetch(
          `${BASE_URL}/api/products/?page=${page}`
        )

        if (!response.ok) {
          throw new Error('Unable to load products.')
        }

        const data = await response.json()

        setProducts(data.results || [])
        setNextPage(data.next)
        setPreviousPage(data.previous)
      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }

    fetchProducts()
  }, [page])

  const styles = {
    container: {
      maxWidth: '1200px',
      margin: '40px auto',
      padding: '20px',
    },
    grid: {
      display: 'grid',
      gridTemplateColumns: 'repeat(auto-fit, minmax(230px, 1fr))',
      gap: '25px',
      marginTop: '30px',
    },
    card: {
      background: 'white',
      padding: '22px',
      borderRadius: '12px',
      boxShadow: '0 2px 10px rgba(0,0,0,0.10)',
      textAlign: 'center',
    },
    image: {
      width: '100%',
      height: '150px',
      objectFit: 'contain',
      marginBottom: '15px',
    },
    button: {
      background: '#287d58',
      color: 'white',
      border: 'none',
      padding: '10px 22px',
      borderRadius: '6px',
      cursor: 'pointer',
      margin: '10px',
    },
  }

  if (loading) {
    return <h2 style={{ textAlign: 'center' }}>Loading products...</h2>
  }

  if (error) {
    return (
      <div style={{ textAlign: 'center', margin: '50px' }}>
        <h2>Something went wrong</h2>
        <p>{error}</p>
        <button style={styles.button} onClick={() => setPage(1)}>
          Try Again
        </button>
      </div>
    )
  }

  return (
    <div style={styles.container}>
      <h2 className="page-title">Pet Products</h2>

      {products.length === 0 ? (
        <p style={{ textAlign: 'center' }}>No products available.</p>
      ) : (
        <div style={styles.grid}>
          {products.map((product) => (
            <div key={product.id} style={styles.card}>
              {product.imageUrl ? (
                <img
                  src={product.imageUrl}
                  alt={product.title}
                  style={styles.image}
                />
              ) : (
                <div style={{ fontSize: '65px', margin: '15px' }}>
                  🐾
                </div>
              )}

              <h3>{product.title}</h3>
              <p>Brand: {product.brand}</p>
              <p>Pet: {product.pet_type}</p>
              <p>Category: {product.category}</p>
              <p>Pack Size: {product.unit}</p>

              <h3 style={{ color: '#287d58' }}>
                ₹{product.price}
              </h3>

              <p>⭐ {product.rating} ({product.total_reviews} reviews)</p>

              <p
                style={{
                  color: product.availability === 'In Stock' ? 'green' : 'red',
                }}
              >
                {product.availability}
              </p>

              {product.is_prescription && (
                <p style={{ color: '#b45309' }}>
                  Vet Prescription Required
                </p>
              )}
            </div>
          ))}
        </div>
      )}

      <div style={{ textAlign: 'center', marginTop: '30px' }}>
        <button
          style={styles.button}
          disabled={!previousPage}
          onClick={() => setPage((current) => current - 1)}
        >
          Previous
        </button>

        <span> Page {page} </span>

        <button
          style={styles.button}
          disabled={!nextPage}
          onClick={() => setPage((current) => current + 1)}
        >
          Next
        </button>
      </div>
    </div>
  )
}

export default Products
