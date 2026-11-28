import Header from "@/components/Header";
import OfferCheck from "@/components/OfferCheck";
import { Academy, Cta, Faq, Footer, Hero, Numbers, Plans, Steps, Tools } from "@/components/Sections";

export default function Home() {
  return (
    <>
      <Header />
      <main>
        <Hero />
        <OfferCheck />
        <Steps />
        <Tools />
        <Academy />
        <Plans />
        <Numbers />
        <Faq />
        <Cta />
      </main>
      <Footer />
    </>
  );
}
