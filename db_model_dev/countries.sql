--
-- PostgreSQL database dump
--

-- Dumped from database version 16.8 (Ubuntu 16.8-0ubuntu0.24.04.1)
-- Dumped by pg_dump version 16.8 (Ubuntu 16.8-0ubuntu0.24.04.1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: countries; Type: TABLE; Schema: public; Owner: dev_comp_afr_user
--

CREATE TABLE public.countries (
    id integer NOT NULL,
    name character varying(255) NOT NULL,
    created_at timestamp without time zone,
    updated_at timestamp without time zone,
    country_phone_code character varying(5) DEFAULT '+000'::character varying NOT NULL,
    country_iso character varying(2) DEFAULT 'MA'::character varying NOT NULL
);


ALTER TABLE public.countries OWNER TO dev_comp_afr_user;

--
-- Name: countries_id_seq; Type: SEQUENCE; Schema: public; Owner: dev_comp_afr_user
--

CREATE SEQUENCE public.countries_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.countries_id_seq OWNER TO dev_comp_afr_user;

--
-- Name: countries_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: dev_comp_afr_user
--

ALTER SEQUENCE public.countries_id_seq OWNED BY public.countries.id;


--
-- Name: countries id; Type: DEFAULT; Schema: public; Owner: dev_comp_afr_user
--

ALTER TABLE ONLY public.countries ALTER COLUMN id SET DEFAULT nextval('public.countries_id_seq'::regclass);


--
-- Data for Name: countries; Type: TABLE DATA; Schema: public; Owner: dev_comp_afr_user
--

COPY public.countries (id, name, created_at, updated_at, country_phone_code, country_iso) FROM stdin;
1	Morocco	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+212	MA
2	Egypt	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+20	EG
3	Senegal	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+221	SN
4	Senegal	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+221	SN
5	Morocco	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+212	MA
6	Burkina Faso	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+226	BF
7	Burundi	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+257	BI
8	Cameroon	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+237	CM
9	Cape Verde	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+238	CV
10	Central African Republic	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+236	CF
11	Chad	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+235	TD
12	Comoros	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+269	KM
13	Congo	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+242	CG
14	Democratic Republic of the Congo	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+243	CD
15	Djibouti	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+253	DJ
16	Egypt	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+20	EG
17	Equatorial Guinea	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+240	GQ
18	Eritrea	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+291	ER
19	Eswatini	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+268	SZ
20	Ethiopia	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+251	ET
21	French Southern Territories	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+262	TF
22	Gabon	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+241	GA
23	Ghana	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+233	GH
24	Guinea	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+224	GN
25	Guinea-Bissau	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+245	GW
26	Ivory Coast	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+225	CI
27	Kenya	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+254	KE
28	Lesotho	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+266	LS
29	Liberia	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+231	LR
30	Libya	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+218	LY
31	Madagascar	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+261	MG
32	Malawi	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+265	MW
33	Mali	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+223	ML
34	Mauritania	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+222	MR
35	Mauritius	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+230	MU
36	Mayotte	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+262	YT
37	Morocco	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+212	MA
38	Mozambique	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+258	MZ
39	Namibia	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+264	NA
40	Niger	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+227	NE
41	Nigeria	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+234	NG
42	Reunion	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+262	RE
43	Rwanda	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+250	RW
44	Saint Helena	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+290	SH
45	Sao Tome and Principe	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+239	ST
46	Senegal	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+221	SN
47	Seychelles	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+248	SC
48	Sierra Leone	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+232	SL
49	Somalia	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+252	SO
50	South Africa	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+27	ZA
51	South Sudan	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+211	SS
52	Sudan	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+249	SD
53	Tanzania	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+255	TZ
54	The Gambia 	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+220	GM
55	Togo	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+228	TG
56	Tunisia	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+216	TN
57	Uganda	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+256	UG
59	Zambia	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+260	ZM
60	Zimbabwe	2025-05-02 11:48:51.866727	2025-05-02 11:48:51.866727	+263	ZW
\.


--
-- Name: countries_id_seq; Type: SEQUENCE SET; Schema: public; Owner: dev_comp_afr_user
--

SELECT pg_catalog.setval('public.countries_id_seq', 60, true);


--
-- Name: countries countries_pkey; Type: CONSTRAINT; Schema: public; Owner: dev_comp_afr_user
--

ALTER TABLE ONLY public.countries
    ADD CONSTRAINT countries_pkey PRIMARY KEY (id);


--
-- Name: ix_countries_id; Type: INDEX; Schema: public; Owner: dev_comp_afr_user
--

CREATE INDEX ix_countries_id ON public.countries USING btree (id);


--
-- PostgreSQL database dump complete
--

