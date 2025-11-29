import React from "react";
import HeroSub from "@/components/SharedComponent/HeroSub";
import { Metadata } from "next";
import MLAssessmentForm from "@/components/MLAssessment/Form";
import TicketSection from "@/components/Home/TicketSection";

export const metadata: Metadata = {
  title: "Depression Prediction | Symposium",
};

const page = () => {
  const breadcrumbLinks = [
    { href: "/", text: "Home" },
    { href: "/ml-assessment", text: "Depression Prediction" },
  ];

  return (
    <>
      <HeroSub
        title="Depression Prediction"
        description="Complete this assessment to predict depression risk. Our ML model analyzes your responses to provide insights. All information is confidential and will be used for analysis purposes only."
        breadcrumbLinks={breadcrumbLinks}
      />
      <MLAssessmentForm />
      <TicketSection />
    </>
  );
};

export default page;

