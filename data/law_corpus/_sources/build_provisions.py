import json
import xml.etree.ElementTree as ET
from pathlib import Path

SCRATCH = Path(r"C:\Users\SHREYAS\.gemini\antigravity\brain\14610dea-54db-49b5-a7d0-7e29581a8ae2\scratch")
OUT_PATH = Path(r"d:\shreyasnb\agreeWiseProject\data\law_corpus\provisions.json")

DPDP_URL = "https://egazette.gov.in/WriteReadData/2023/248045.pdf"
GDPR_URL = "https://publications.europa.eu/resource/cellar/3e485e15-11bd-11e6-ba9a-01aa75ed71a1.0006.03/DOC_1"

dpdp_records = [
    {
        "id": "DPDP-4",
        "law": "DPDP Act 2023",
        "provision": "Section 4",
        "heading": "Grounds for processing personal data",
        "text": (
            "4. (1) A person may process the personal data of a Data Principal only in accordance with the provisions of this Act and for a lawful purpose,—\n"
            "(a) for which the Data Principal has given her consent; or\n"
            "(b) for certain legitimate uses.\n"
            "(2) For the purposes of this section, the expression “lawful purpose” means any purpose which is not expressly forbidden by law."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-5(1)",
        "law": "DPDP Act 2023",
        "provision": "Section 5(1)",
        "heading": "Notice",
        "text": (
            "5. (1) Every request made to a Data Principal under section 6 for consent shall be accompanied or preceded by a notice given by the Data Fiduciary to the Data Principal, informing her,—\n"
            "(i) the personal data and the purpose for which the same is proposed to be processed;\n"
            "(ii) the manner in which she may exercise her rights under sub-section (4) of section 6 and section 13; and\n"
            "(iii) the manner in which the Data Principal may make a complaint to the Board,\n"
            "in such manner and as may be prescribed.\n"
            "Illustration.\n"
            "X, an individual, opens a bank account using the mobile app or website of Y, a bank. To complete the Know-Your-Customer requirements under law for opening of bank account, X opts for processing of her personal data by Y in a live, video-based customer identification process. Y shall accompany or precede the request for the personal data with notice to X, describing the personal data and the purpose of its processing."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-5(2)",
        "law": "DPDP Act 2023",
        "provision": "Section 5(2)",
        "heading": "Notice",
        "text": (
            "(2) Where a Data Principal has given her consent for the processing of her personal data before the date of commencement of this Act,—\n"
            "(a) the Data Fiduciary shall, as soon as it is reasonably practicable, give to the Data Principal a notice informing her,—\n"
            "(i) the personal data and the purpose for which the same has been processed;\n"
            "(ii) the manner in which she may exercise her rights under sub-section (4) of section 6 and section 13; and\n"
            "(iii) the manner in which the Data Principal may make a complaint to the Board,\n"
            "in such manner and as may be prescribed.\n"
            "(b) the Data Fiduciary may continue to process the personal data until and unless the Data Principal withdraws her consent.\n"
            "Illustration.\n"
            "X, an individual, gave her consent to the processing of her personal data for an online shopping app or website operated by Y, an e-commerce service provider, before the commencement of this Act. Upon commencement of the Act, Y shall, as soon as practicable, give through email, in-app notification or other effective method information to X, describing the personal data and the purpose of its processing."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-5(3)",
        "law": "DPDP Act 2023",
        "provision": "Section 5(3)",
        "heading": "Notice",
        "text": (
            "(3) The Data Fiduciary shall give the Data Principal the option to access the contents of the notice referred to in sub-sections (1) and (2) in English or any language specified in the Eighth Schedule to the Constitution."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-6(1)",
        "law": "DPDP Act 2023",
        "provision": "Section 6(1)",
        "heading": "Consent",
        "text": (
            "6. (1) The consent given by the Data Principal shall be free, specific, informed, unconditional and unambiguous with a clear affirmative action, and shall signify an agreement to the processing of her personal data for the specified purpose and be limited to such personal data as is necessary for such specified purpose.\n"
            "Illustration.\n"
            "X, an individual, downloads Y, a telemedicine app. Y requests the consent of X for (i) the processing of her personal data for making available telemedicine services, and (ii) accessing her mobile phone contact list, and X signifies her consent to both. Since phone contact list is not necessary for making available telemedicine services, her consent shall be limited to the processing of her personal data for making available telemedicine services."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-6(2)",
        "law": "DPDP Act 2023",
        "provision": "Section 6(2)",
        "heading": "Consent",
        "text": (
            "(2) Any part of consent referred in sub-section (1) which constitutes an infringement of the provisions of this Act or the rules made thereunder or any other law for the time being in force shall be invalid to the extent of such infringement.\n"
            "Illustration.\n"
            "X, an individual, buys an insurance policy using the mobile app or website of Y, an insurer. She gives to Y her consent for (i) the processing of her personal data by Y for the purpose of issuing the policy, and (ii) waiving her right to file a complaint to the Data Protection Board of India. Part (ii) of the consent, relating to waiver of her right to file a complaint, shall be invalid."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-6(3)",
        "law": "DPDP Act 2023",
        "provision": "Section 6(3)",
        "heading": "Consent",
        "text": (
            "(3) Every request for consent under the provisions of this Act or the rules made thereunder shall be presented to the Data Principal in a clear and plain language, giving her the option to access such request in English or any language specified in the Eighth Schedule to the Constitution and providing the contact details of a Data Protection Officer, where applicable, or of any other person authorised by the Data Fiduciary to respond to any communication from the Data Principal for the purpose of exercise of her rights under the provisions of this Act."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-6(4)",
        "law": "DPDP Act 2023",
        "provision": "Section 6(4)",
        "heading": "Consent",
        "text": (
            "(4) Where consent given by the Data Principal is the basis of processing of personal data, such Data Principal shall have the right to withdraw her consent at any time, with the ease of doing so being comparable to the ease with which such consent was given."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-6(5)",
        "law": "DPDP Act 2023",
        "provision": "Section 6(5)",
        "heading": "Consent",
        "text": (
            "(5) The consequences of the withdrawal referred to in sub-section (4) shall be borne by the Data Principal, and such withdrawal shall not affect the legality of processing of the personal data based on consent before its withdrawal.\n"
            "Illustration.\n"
            "X, an individual, is the user of an online shopping app or website operated by Y, an e-commerce service provider. X consents to the processing of her personal data by Y for the purpose of fulfilling her supply order and places an order for supply of a good while making payment for the same. If X withdraws her consent, Y may stop enabling X to use the app or website for placing orders, but may not stop the processing for supply of the goods already ordered and paid for by X."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-6(6)",
        "law": "DPDP Act 2023",
        "provision": "Section 6(6)",
        "heading": "Consent",
        "text": (
            "(6) If a Data Principal withdraws her consent to the processing of personal data under sub-section (5), the Data Fiduciary shall, within a reasonable time, cease and cause its Data Processors to cease processing the personal data of such Data Principal unless such processing without her consent is required or authorised under the provisions of this Act or the rules made thereunder or any other law for the time being in force in India.\n"
            "Illustration.\n"
            "X, a telecom service provider, enters into a contract with Y, a Data Processor, for emailing telephone bills to the customers of X. Z, a customer of X, who had earlier given her consent to X for the processing of her personal data for emailing of bills, downloads the mobile app of X and opts to receive bills only on the app. X shall itself cease, and shall cause Y to cease, the processing of the personal data of Z for emailing bills."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-6(7)",
        "law": "DPDP Act 2023",
        "provision": "Section 6(7)",
        "heading": "Consent",
        "text": (
            "(7) The Data Principal may give, manage, review or withdraw her consent to the Data Fiduciary through a Consent Manager."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-6(8)",
        "law": "DPDP Act 2023",
        "provision": "Section 6(8)",
        "heading": "Consent",
        "text": (
            "(8) The Consent Manager shall be accountable to the Data Principal and shall act on her behalf in such manner and subject to such obligations as may be prescribed."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-6(9)",
        "law": "DPDP Act 2023",
        "provision": "Section 6(9)",
        "heading": "Consent",
        "text": (
            "(9) Every Consent Manager shall be registered with the Board in such manner and subject to such technical, operational, financial and other conditions as may be prescribed."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-6(10)",
        "law": "DPDP Act 2023",
        "provision": "Section 6(10)",
        "heading": "Consent",
        "text": (
            "(10) Where a consent given by the Data Principal is the basis of processing of personal data and a question arises in this regard in a proceeding, the Data Fiduciary shall be obliged to prove that a notice was given by her to the Data Principal and consent was given by such Data Principal to the Data Fiduciary in accordance with the provisions of this Act and the rules made thereunder."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-7(a)",
        "law": "DPDP Act 2023",
        "provision": "Section 7(a)",
        "heading": "Certain legitimate uses",
        "text": (
            "7. A Data Fiduciary may process personal data of a Data Principal for any of following uses, namely:—\n"
            "(a) for the specified purpose for which the Data Principal has voluntarily provided her personal data to the Data Fiduciary, and in respect of which she has not indicated to the Data Fiduciary that she does not consent to the use of her personal data.\n"
            "Illustrations.\n"
            "(I) X, an individual, makes a purchase at Y, a pharmacy. She voluntarily provides Y her personal data and requests Y to acknowledge receipt of the payment made for the purchase by sending a message to her mobile phone. Y may process the personal data of X for the purpose of sending the receipt.\n"
            "(II) X, an individual, electronically messages Y, a real estate broker, requesting Y to help identify a suitable rented accommodation for her and shares her personal data for this purpose. Y may process her personal data to identify and intimate to her the details of accommodation available on rent. Subsequently, X informs Y that X no longer needs help from Y. Y shall cease to process the personal data of X;"
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-7(b)",
        "law": "DPDP Act 2023",
        "provision": "Section 7(b)",
        "heading": "Certain legitimate uses",
        "text": (
            "(b) for the State and any of its instrumentalities to provide or issue to the Data Principal such subsidy, benefit, service, certificate, licence or permit as may be prescribed, where—\n"
            "(i) she has previously consented to the processing of her personal data by the State or any of its instrumentalities for any subsidy, benefit, service, certificate, licence or permit; or\n"
            "(ii) such personal data is available in digital form in, or in non-digital form and digitised subsequently from, any database, register, book or other document which is maintained by the State or any of its instrumentalities and is notified by the Central Government,\n"
            "subject to standards followed for processing being in accordance with the policy issued by the Central Government or any law for the time being in force for governance of personal data.\n"
            "Illustration.\n"
            "X. a pregnant woman, enrols herself on an app or website to avail of government’s maternity benefits programme, while consenting to provide her personal data for the purpose of availing of such benefits. Government may process the personal data of X processing to determine her eligibility to receive any other prescribed benefit from the government;"
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-7(c)",
        "law": "DPDP Act 2023",
        "provision": "Section 7(c)",
        "heading": "Certain legitimate uses",
        "text": (
            "(c) for the performance by the State or any of its instrumentalities of any function under any law for the time being in force in India or in the interest of sovereignty and integrity of India or security of the State;"
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-7(d)",
        "law": "DPDP Act 2023",
        "provision": "Section 7(d)",
        "heading": "Certain legitimate uses",
        "text": (
            "(d) for fulfilling any obligation under any law for the time being in force in India on any person to disclose any information to the State or any of its instrumentalities, subject to such processing being in accordance with the provisions regarding disclosure of such information in any other law for the time being in force;"
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-7(e)",
        "law": "DPDP Act 2023",
        "provision": "Section 7(e)",
        "heading": "Certain legitimate uses",
        "text": (
            "(e) for compliance with any judgment or decree or order issued under any law for the time being in force in India, or any judgment or order relating to claims of a contractual or civil nature under any law for the time being in force outside India;"
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-7(f)",
        "law": "DPDP Act 2023",
        "provision": "Section 7(f)",
        "heading": "Certain legitimate uses",
        "text": (
            "(f) for responding to a medical emergency involving a threat to the life or immediate threat to the health of the Data Principal or any other individual;"
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-7(g)",
        "law": "DPDP Act 2023",
        "provision": "Section 7(g)",
        "heading": "Certain legitimate uses",
        "text": (
            "(g) for taking measures to provide medical treatment or health services to any individual during an epidemic, outbreak of disease, or any other threat to public health;"
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-7(h)",
        "law": "DPDP Act 2023",
        "provision": "Section 7(h)",
        "heading": "Certain legitimate uses",
        "text": (
            "(h) for taking measures to ensure safety of, or provide assistance or services to, any individual during any disaster, or any breakdown of public order.\n"
            "Explanation.—For the purposes of this clause, the expression “disaster” shall have the same meaning as assigned to it in clause (d) of section 2 of the Disaster Management Act, 2005; or"
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-7(i)",
        "law": "DPDP Act 2023",
        "provision": "Section 7(i)",
        "heading": "Certain legitimate uses",
        "text": (
            "(i) for the purposes of employment or those related to safeguarding the employer from loss or liability, such as prevention of corporate espionage, maintenance of confidentiality of trade secrets, intellectual property, classified information or provision of any service or benefit sought by a Data Principal who is an employee."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-8(1)",
        "law": "DPDP Act 2023",
        "provision": "Section 8(1)",
        "heading": "General obligations of Data Fiduciary",
        "text": (
            "8. (1) A Data Fiduciary shall, irrespective of any agreement to the contrary or failure of a Data Principal to carry out the duties provided under this Act, be responsible for complying with the provisions of this Act and the rules made thereunder in respect of any processing undertaken by it or on its behalf by a Data Processor."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-8(2)",
        "law": "DPDP Act 2023",
        "provision": "Section 8(2)",
        "heading": "General obligations of Data Fiduciary",
        "text": (
            "(2) A Data Fiduciary may engage, appoint, use or otherwise involve a Data Processor to process personal data on its behalf for any activity related to offering of goods or services to Data Principals only under a valid contract."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-8(3)",
        "law": "DPDP Act 2023",
        "provision": "Section 8(3)",
        "heading": "General obligations of Data Fiduciary",
        "text": (
            "(3) Where personal data processed by a Data Fiduciary is likely to be—\n"
            "(a) used to make a decision that affects the Data Principal; or\n"
            "(b) disclosed to another Data Fiduciary,\n"
            "the Data Fiduciary processing such personal data shall ensure its completeness, accuracy and consistency."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-8(4)",
        "law": "DPDP Act 2023",
        "provision": "Section 8(4)",
        "heading": "General obligations of Data Fiduciary",
        "text": (
            "(4) A Data Fiduciary shall implement appropriate technical and organisational measures to ensure effective observance of the provisions of this Act and the rules made thereunder."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-8(5)",
        "law": "DPDP Act 2023",
        "provision": "Section 8(5)",
        "heading": "General obligations of Data Fiduciary",
        "text": (
            "(5) A Data Fiduciary shall protect personal data in its possession or under its control, including in respect of any processing undertaken by it or on its behalf by a Data Processor, by taking reasonable security safeguards to prevent personal data breach."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-8(6)",
        "law": "DPDP Act 2023",
        "provision": "Section 8(6)",
        "heading": "General obligations of Data Fiduciary",
        "text": (
            "(6) In the event of a personal data breach, the Data Fiduciary shall give the Board and each affected Data Principal, intimation of such breach in such form and manner as may be prescribed."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-8(7)",
        "law": "DPDP Act 2023",
        "provision": "Section 8(7)",
        "heading": "General obligations of Data Fiduciary",
        "text": (
            "(7) A Data Fiduciary shall, unless retention is necessary for compliance with any law for the time being in force,—\n"
            "(a) erase personal data, upon the Data Principal withdrawing her consent or as soon as it is reasonable to assume that the specified purpose is no longer being served, whichever is earlier; and\n"
            "(b) cause its Data Processor to erase any personal data that was made available by the Data Fiduciary for processing to such Data Processor.\n"
            "Illustrations.\n"
            "(I) X, an individual, registers herself on an online marketplace operated by Y, an e-commerce service provider. X gives her consent to Y for the processing of her personal data for selling her used car. The online marketplace helps conclude the sale. Y shall no longer retain her personal data.\n"
            "(II) X, an individual, decides to close her savings account with Y, a bank. Y is required by law applicable to banks to maintain the record of the identity of its clients for a period of ten years beyond closing of accounts. Since retention is necessary for compliance with law, Y shall retain X’s personal data for the said period."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-8(8)",
        "law": "DPDP Act 2023",
        "provision": "Section 8(8)",
        "heading": "General obligations of Data Fiduciary",
        "text": (
            "(8) The purpose referred to in clause (a) of sub-section (7) shall be deemed to no longer be served, if the Data Principal does not—\n"
            "(a) approach the Data Fiduciary for the performance of the specified purpose; and\n"
            "(b) exercise any of her rights in relation to such processing,\n"
            "for such time period as may be prescribed, and different time periods may be prescribed for different classes of Data Fiduciaries and for different purposes."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-8(9)",
        "law": "DPDP Act 2023",
        "provision": "Section 8(9)",
        "heading": "General obligations of Data Fiduciary",
        "text": (
            "(9) A Data Fiduciary shall publish, in such manner as may be prescribed, the business contact information of a Data Protection Officer, if applicable, or a person who is able to answer on behalf of the Data Fiduciary, the questions, if any, raised by the Data Principal about the processing of her personal data."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-8(10)",
        "law": "DPDP Act 2023",
        "provision": "Section 8(10)",
        "heading": "General obligations of Data Fiduciary",
        "text": (
            "(10) A Data Fiduciary shall establish an effective mechanism to redress the grievances of Data Principals."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-8(11)",
        "law": "DPDP Act 2023",
        "provision": "Section 8(11)",
        "heading": "General obligations of Data Fiduciary",
        "text": (
            "(11) For the purposes of this section, it is hereby clarified that a Data Principal shall be considered as not having approached the Data Fiduciary for the performance of the specified purpose, in any period during which she has not initiated contact with the Data Fiduciary for such performance, in person or by way of communication in electronic or physical form."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-9",
        "law": "DPDP Act 2023",
        "provision": "Section 9",
        "heading": "Processing of personal data of children",
        "text": (
            "9. (1) The Data Fiduciary shall, before processing any personal data of a child or a person with disability who has a lawful guardian obtain verifiable consent of the parent of such child or the lawful guardian, as the case may be, in such manner as may be prescribed.\n"
            "Explanation.—For the purpose of this sub-section, the expression “consent of the parent” includes the consent of lawful guardian, wherever applicable.\n"
            "(2) A Data Fiduciary shall not undertake such processing of personal data that is likely to cause any detrimental effect on the well-being of a child.\n"
            "(3) A Data Fiduciary shall not undertake tracking or behavioural monitoring of children or targeted advertising directed at children.\n"
            "(4) The provisions of sub-sections (1) and (3) shall not be applicable to processing of personal data of a child by such classes of Data Fiduciaries or for such purposes, and subject to such conditions, as may be prescribed.\n"
            "(5) The Central Government may, if satisfied that a Data Fiduciary has ensured that its processing of personal data of children is done in a manner that is verifiably safe, notify for such processing by such Data Fiduciary the age above which that Data Fiduciary shall be exempt from the applicability of all or any of the obligations under sub-sections (1) and (3) in respect of processing by that Data Fiduciary as the notification may specify."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-11",
        "law": "DPDP Act 2023",
        "provision": "Section 11",
        "heading": "Right to access information about personal data",
        "text": (
            "11. (1) The Data Principal shall have the right to obtain from the Data Fiduciary to whom she has previously given consent, including consent as referred to in clause (a) of section 7 (hereinafter referred to as the said Data Fiduciary), for processing of personal data, upon making to it a request in such manner as may be prescribed,—\n"
            "(a) a summary of personal data which is being processed by such Data Fiduciary and the processing activities undertaken by that Data Fiduciary with respect to such personal data;\n"
            "(b) the identities of all other Data Fiduciaries and Data Processors with whom the personal data has been shared by such Data Fiduciary, along with a description of the personal data so shared; and\n"
            "(c) any other information related to the personal data of such Data Principal and its processing, as may be prescribed.\n"
            "(2) Nothing contained in clause (b) or clause (c) of sub-section (1) shall apply in respect of the sharing of any personal data by the said Data Fiduciary with any other Data Fiduciary authorised by law to obtain such personal data, where such sharing is pursuant to a request made in writing by such other Data Fiduciary for the purpose of prevention or detection or investigation of offences or cyber incidents, or for prosecution or punishment of offences."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-12",
        "law": "DPDP Act 2023",
        "provision": "Section 12",
        "heading": "Right to correction and erasure of personal data",
        "text": (
            "12. (1) A Data Principal shall have the right to correction, completion, updating and erasure of her personal data for the processing of which she has previously given consent, including consent as referred to in clause (a) of section 7, in accordance with any requirement or procedure under any law for the time being in force.\n"
            "(2) A Data Fiduciary shall, upon receiving a request for correction, completion or updating from a Data Principal,—\n"
            "(a) correct the inaccurate or misleading personal data;\n"
            "(b) complete the incomplete personal data; and\n"
            "(c) update the personal data.\n"
            "(3) A Data Principal shall make a request in such manner as may be prescribed to the Data Fiduciary for erasure of her personal data, and upon receipt of such a request, the Data Fiduciary shall erase her personal data unless retention of the same is necessary for the specified purpose or for compliance with any law for the time being in force."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-13",
        "law": "DPDP Act 2023",
        "provision": "Section 13",
        "heading": "Right of grievance redressal",
        "text": (
            "13. (1) A Data Principal shall have the right to have readily available means of grievance redressal provided by a Data Fiduciary or Consent Manager in respect of any act or omission of such Data Fiduciary or Consent Manager regarding the performance of its obligations in relation to the personal data of such Data Principal or the exercise of her rights under the provisions of this Act and the rules made thereunder.\n"
            "(2) The Data Fiduciary or Consent Manager shall respond to any grievances referred to in sub-section (1) within such period as may be prescribed from the date of its receipt for all or any class of Data Fiduciaries.\n"
            "(3) The Data Principal shall exhaust the opportunity of redressing her grievance under this section before approaching the Board."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-14",
        "law": "DPDP Act 2023",
        "provision": "Section 14",
        "heading": "Right to nominate",
        "text": (
            "14. (1) A Data Principal shall have the right to nominate, in such manner as may be prescribed, any other individual, who shall, in the event of death or incapacity of the Data Principal, exercise the rights of the Data Principal in accordance with the provisions of this Act and the rules made thereunder.\n"
            "(2) For the purposes of this section, the expression “incapacity” means inability to exercise the rights of the Data Principal under the provisions of this Act or the rules made thereunder due to unsoundness of mind or infirmity of body."
        ),
        "source_url": DPDP_URL,
    },
    {
        "id": "DPDP-16",
        "law": "DPDP Act 2023",
        "provision": "Section 16",
        "heading": "Processing of personal data outside India",
        "text": (
            "16. (1) The Central Government may, by notification, restrict the transfer of personal data by a Data Fiduciary for processing to such country or territory outside India as may be so notified.\n"
            "(2) Nothing contained in this section shall restrict the applicability of any law for the time being in force in India that provides for a higher degree of protection for or restriction on transfer of personal data by a Data Fiduciary outside India in relation to any personal data or Data Fiduciary or class thereof."
        ),
        "source_url": DPDP_URL,
    },
]

# Parse GDPR XHTML
xhtml = (SCRATCH / "gdpr.xhtml").read_text(encoding="utf-8")
root = ET.fromstring(xhtml.encode("utf-8"))
ns = {"x": "http://www.w3.org/1999/xhtml"}

def extract_elem_text(elem):
    tag = elem.tag.split("}")[-1]
    if tag == "table":
        rows = []
        for tr in elem.findall("./x:tbody/x:tr", ns) or elem.findall("./x:tr", ns):
            tds = tr.findall("./x:td", ns)
            cells = []
            for td in tds:
                cell_parts = []
                for child in td:
                    t = extract_elem_text(child)
                    if t:
                        cell_parts.append(t)
                if not cell_parts:
                    raw = " ".join("".join(td.itertext()).replace("\xa0", " ").split())
                    if raw:
                        cell_parts.append(raw)
                if cell_parts:
                    cells.append("\n".join(cell_parts))
            if cells:
                if len(cells) == 2 and "\n" not in cells[0]:
                    rows.append(f"{cells[0]} {cells[1]}")
                else:
                    rows.append("\n".join(cells))
        return "\n".join(rows)
    elif tag == "p":
        txt = "".join(elem.itertext()).replace("\xa0", " ")
        return " ".join(txt.split())
    else:
        parts = []
        for child in elem:
            t = extract_elem_text(child)
            if t:
                parts.append(t)
        return "\n".join(parts)

gdpr_records = []
for art_num in [5, 6, 7, 13, 15, 17, 32, 33, 44]:
    art_div = root.find(f".//x:div[@id='art_{art_num}']", ns)
    heading = extract_elem_text(art_div.find("./x:div[@class='eli-title']/x:p[@class='oj-sti-art']", ns))
    paras = []
    for child in art_div:
        cclass = child.attrib.get("class", "")
        if cclass in ("eli-title", "oj-ti-art"):
            continue
        txt = extract_elem_text(child)
        if txt:
            paras.append(txt)
    full_text = "\n".join(paras)
    if len(full_text) <= 1500 or len(paras) == 1:
        gdpr_records.append({
            "id": f"GDPR-{art_num}",
            "law": "GDPR",
            "provision": f"Article {art_num}",
            "heading": heading,
            "text": full_text,
            "source_url": GDPR_URL,
        })
    else:
        for idx, ptxt in enumerate(paras, start=1):
            gdpr_records.append({
                "id": f"GDPR-{art_num}({idx})",
                "law": "GDPR",
                "provision": f"Article {art_num}({idx})",
                "heading": heading,
                "text": ptxt,
                "source_url": GDPR_URL,
            })

all_records = dpdp_records + gdpr_records
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(json.dumps(all_records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Wrote {len(all_records)} records ({len(dpdp_records)} DPDP, {len(gdpr_records)} GDPR) to {OUT_PATH}")
