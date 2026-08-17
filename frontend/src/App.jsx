import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query';
import { HashRouter, Routes, Route } from 'react-router-dom';
//
import { Home } from "@/pages/Home";
import { ProductDetail } from '@/pages/Product';
import { ProductCreate } from '@/pages/Product/create';
import { Login } from "@/pages/Login";
import { Signup } from "@/pages/Signup";
import { CartPage } from "@/pages/Cart";
import { CheckoutPage } from "@/pages/Checkout";
import { OrderSuccessPage } from "@/pages/OrderSuccess";
import { OrdersPage } from "@/pages/Orders";

//
import { Layout } from "@/components/Layout";


const queryClient = new QueryClient();


function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <HashRouter>
        <Layout>
          <Routes>
            <Route path="/" element={<Home />}/>
            <Route path="/product/:id" element={ <ProductDetail /> } />
            <Route path="/product/create" element={<ProductCreate />} />
            <Route path="/cart" element={<CartPage />} />
            <Route path="/checkout" element={<CheckoutPage />} />
            <Route path="/order-success" element={<OrderSuccessPage />} />
            <Route path="/orders" element={<OrdersPage />} />
            <Route path="/login" element={<Login />}/>
            <Route path="/signup" element={<Signup />}/>
          </Routes>
        </Layout>
      </HashRouter>
    </QueryClientProvider>
  )
}

export default App
