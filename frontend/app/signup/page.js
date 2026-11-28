import Header from "@/components/Header";
import AuthForm from "@/components/AuthForm";

export const metadata = { title: "Create account — Aqyl Invest" };

export default function SignUp() {
  return (<><Header /><AuthForm mode="signup" /></>);
}
