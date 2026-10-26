"""
seed_data.py — Run once to populate SARMS with 50 articles and 20 reviewers.
Usage: python seed_data.py
"""
import sqlite3
from werkzeug.security import generate_password_hash

DB_PATH = "database/sarms.db"

# ── 20 REVIEWER PROFILES ─────────────────────────────────────────────────────

REVIEWERS = [
    {
        "name": "Dr. Aisha Rahman",
        "email": "aisha.rahman@sarms.com",
        "research_areas": "Machine Learning, Deep Learning, Neural Networks",
        "expertise_keywords": "CNN, RNN, LSTM, transformer, classification, regression, PyTorch, TensorFlow",
        "biography": "Senior researcher in deep learning with focus on image and sequence modelling."
    },
    {
        "name": "Dr. James Okoye",
        "email": "james.okoye@sarms.com",
        "research_areas": "Natural Language Processing, Text Mining, Information Retrieval",
        "expertise_keywords": "BERT, GPT, TF-IDF, word embeddings, sentiment analysis, text classification, NER",
        "biography": "NLP researcher with over 10 years experience in computational linguistics."
    },
    {
        "name": "Dr. Li Wei",
        "email": "li.wei@sarms.com",
        "research_areas": "Computer Vision, Image Processing, Object Detection",
        "expertise_keywords": "YOLO, ResNet, GAN, image segmentation, feature extraction, OpenCV",
        "biography": "Specialises in real-time object detection and visual recognition systems."
    },
    {
        "name": "Dr. Fatima Al-Zahra",
        "email": "fatima.alzahra@sarms.com",
        "research_areas": "Cybersecurity, Network Security, Cryptography",
        "expertise_keywords": "intrusion detection, encryption, firewall, malware analysis, vulnerability, penetration testing",
        "biography": "Cybersecurity expert focused on network intrusion detection and threat intelligence."
    },
    {
        "name": "Dr. Carlos Mendez",
        "email": "carlos.mendez@sarms.com",
        "research_areas": "Data Mining, Big Data, Knowledge Discovery",
        "expertise_keywords": "clustering, association rules, Hadoop, Spark, data warehousing, pattern recognition",
        "biography": "Data mining researcher working on large-scale knowledge extraction systems."
    },
    {
        "name": "Dr. Priya Nair",
        "email": "priya.nair@sarms.com",
        "research_areas": "Federated Learning, Privacy-Preserving Machine Learning, Distributed Systems",
        "expertise_keywords": "federated learning, differential privacy, secure aggregation, edge computing, model poisoning",
        "biography": "Researches privacy-preserving AI techniques in distributed and federated settings."
    },
    {
        "name": "Dr. Ahmed Hassan",
        "email": "ahmed.hassan@sarms.com",
        "research_areas": "Reinforcement Learning, Robotics, Autonomous Systems",
        "expertise_keywords": "Q-learning, policy gradient, reward shaping, robot navigation, multi-agent systems",
        "biography": "Works on reinforcement learning algorithms for autonomous robotic control."
    },
    {
        "name": "Dr. Sofia Petrov",
        "email": "sofia.petrov@sarms.com",
        "research_areas": "Bioinformatics, Computational Biology, Genomics",
        "expertise_keywords": "DNA sequencing, protein structure, gene expression, phylogenetics, BLAST, sequence alignment",
        "biography": "Computational biologist applying ML to genomic data analysis."
    },
    {
        "name": "Dr. Kevin Tan",
        "email": "kevin.tan@sarms.com",
        "research_areas": "Cloud Computing, Distributed Systems, Edge Computing",
        "expertise_keywords": "microservices, Docker, Kubernetes, serverless, load balancing, fault tolerance",
        "biography": "Cloud systems researcher focused on scalable distributed architectures."
    },
    {
        "name": "Dr. Amara Diallo",
        "email": "amara.diallo@sarms.com",
        "research_areas": "Healthcare Informatics, Medical Image Analysis, Clinical Decision Support",
        "expertise_keywords": "EHR, medical imaging, diagnosis, radiology, patient data, clinical NLP",
        "biography": "Applies AI to healthcare data for clinical decision support and diagnostics."
    },
    {
        "name": "Dr. Rajan Patel",
        "email": "rajan.patel@sarms.com",
        "research_areas": "Internet of Things, Sensor Networks, Embedded Systems",
        "expertise_keywords": "IoT, MQTT, sensor fusion, microcontroller, smart home, energy harvesting",
        "biography": "IoT systems researcher developing low-power intelligent sensor networks."
    },
    {
        "name": "Dr. Elena Volkova",
        "email": "elena.volkova@sarms.com",
        "research_areas": "Explainable AI, Fairness in Machine Learning, AI Ethics",
        "expertise_keywords": "SHAP, LIME, model interpretability, bias detection, fairness metrics, transparency",
        "biography": "Researches explainability and fairness in AI systems for high-stakes domains."
    },
    {
        "name": "Dr. Omar Shaikh",
        "email": "omar.shaikh@sarms.com",
        "research_areas": "Blockchain, Decentralised Systems, Smart Contracts",
        "expertise_keywords": "Ethereum, Solidity, consensus mechanisms, cryptocurrency, distributed ledger, DeFi",
        "biography": "Blockchain researcher working on smart contract security and decentralised applications."
    },
    {
        "name": "Dr. Yuki Tanaka",
        "email": "yuki.tanaka@sarms.com",
        "research_areas": "Human Computer Interaction, User Experience, Accessibility",
        "expertise_keywords": "usability testing, SUS, eye tracking, interface design, accessibility, UX evaluation",
        "biography": "HCI researcher focused on usability evaluation and accessible interface design."
    },
    {
        "name": "Dr. Blessing Osei",
        "email": "blessing.osei@sarms.com",
        "research_areas": "Recommendation Systems, Collaborative Filtering, Information Filtering",
        "expertise_keywords": "matrix factorisation, content-based filtering, user modelling, cold start, SVD",
        "biography": "Recommendation systems researcher specialising in personalisation and cold-start problems."
    },
    {
        "name": "Dr. Ivan Kozlov",
        "email": "ivan.kozlov@sarms.com",
        "research_areas": "Graph Neural Networks, Social Network Analysis, Link Prediction",
        "expertise_keywords": "GNN, GraphSAGE, node classification, community detection, knowledge graphs, GCN",
        "biography": "Graph learning researcher applying GNNs to social and knowledge graph problems."
    },
    {
        "name": "Dr. Nadia Bouchard",
        "email": "nadia.bouchard@sarms.com",
        "research_areas": "Speech Recognition, Audio Processing, Voice Interfaces",
        "expertise_keywords": "ASR, Whisper, mel spectrogram, acoustic modelling, speaker diarisation, TTS",
        "biography": "Speech and audio researcher building robust automatic speech recognition systems."
    },
    {
        "name": "Dr. Samuel Adeyemi",
        "email": "samuel.adeyemi@sarms.com",
        "research_areas": "Software Engineering, Agile Development, Code Quality",
        "expertise_keywords": "refactoring, unit testing, CI/CD, design patterns, technical debt, code smell",
        "biography": "Software engineering researcher focused on code quality and agile development practices."
    },
    {
        "name": "Dr. Mei Lin",
        "email": "mei.lin@sarms.com",
        "research_areas": "Quantum Computing, Quantum Machine Learning, Optimisation",
        "expertise_keywords": "qubit, quantum circuits, variational algorithms, QAOA, quantum annealing, Qiskit",
        "biography": "Quantum computing researcher exploring quantum advantage in machine learning tasks."
    },
    {
        "name": "Dr. Hassan Al-Rashid",
        "email": "hassan.alrashid@sarms.com",
        "research_areas": "Autonomous Vehicles, Computer Vision, LiDAR Processing",
        "expertise_keywords": "self-driving, LiDAR, SLAM, path planning, sensor fusion, object tracking",
        "biography": "Autonomous systems researcher working on perception and navigation for self-driving vehicles."
    },
]

# ── 50 ARTICLES ───────────────────────────────────────────────────────────────

ARTICLES = [
    {
        "title": "A Survey of Transformer Models for Natural Language Processing",
        "abstract": "Transformer-based architectures have revolutionised natural language processing since the introduction of BERT and GPT. This paper surveys the major transformer variants including BERT, RoBERTa, GPT-2, GPT-3, T5, and XLNet, comparing their pre-training objectives, fine-tuning strategies, and performance across downstream NLP tasks such as sentiment analysis, named entity recognition, question answering, and text summarisation. We analyse the computational complexity of attention mechanisms and review efficient transformer variants including Longformer, Reformer, and Linformer that address the quadratic scaling problem. We conclude with open challenges in low-resource NLP and multilingual transfer learning.",
        "keywords": "transformer, BERT, GPT, NLP, attention mechanism, pre-training, fine-tuning, text classification"
    },
    {
        "title": "Deep Learning for Medical Image Segmentation: A Systematic Review",
        "abstract": "Medical image segmentation is a critical step in clinical diagnosis and treatment planning. This systematic review examines deep learning approaches for segmenting anatomical structures in MRI, CT, and X-ray images. We review U-Net and its variants, attention mechanisms in segmentation networks, and the application of generative adversarial networks for data augmentation in medical contexts. Special attention is given to challenges including limited annotated data, class imbalance, and domain shift between imaging modalities. We evaluate methods on benchmark datasets including BraTS for brain tumour segmentation and ISIC for skin lesion segmentation, reporting Dice scores and Hausdorff distances.",
        "keywords": "medical imaging, segmentation, U-Net, deep learning, MRI, CNN, GAN, data augmentation"
    },
    {
        "title": "Federated Learning for Privacy-Preserving Healthcare Data Analysis",
        "abstract": "Healthcare data is highly sensitive and subject to strict privacy regulations that prevent centralised data collection. Federated learning offers a solution by training machine learning models across distributed hospital nodes without sharing raw patient data. This paper proposes a federated learning framework for predicting patient readmission risk using electronic health records. We implement FedAvg and FedProx aggregation strategies and evaluate performance under non-IID data distributions across ten simulated hospital nodes. Differential privacy mechanisms are incorporated to provide formal privacy guarantees. Results show that our federated model achieves within 3% accuracy of a centralised baseline while preserving patient privacy.",
        "keywords": "federated learning, privacy, healthcare, differential privacy, EHR, distributed learning, FedAvg"
    },
    {
        "title": "Intrusion Detection in IoT Networks Using Machine Learning",
        "abstract": "The proliferation of Internet of Things devices has introduced significant cybersecurity vulnerabilities due to resource-constrained hardware and heterogeneous communication protocols. This paper presents a lightweight intrusion detection system for IoT networks using ensemble machine learning methods. We extract network flow features including packet size, inter-arrival time, and protocol flags, and evaluate Random Forest, XGBoost, and a stacked ensemble classifier on the N-BaIoT and UNSW-NB15 datasets. Our system achieves 98.7% detection accuracy with a false positive rate below 0.5%, while maintaining a low computational footprint suitable for deployment on edge gateways.",
        "keywords": "IoT, intrusion detection, machine learning, cybersecurity, network security, edge computing, ensemble"
    },
    {
        "title": "Graph Neural Networks for Social Network Analysis and Community Detection",
        "abstract": "Social networks exhibit complex relational structures that are naturally represented as graphs. This paper applies graph neural networks to two tasks: community detection and link prediction in large-scale social networks. We implement GraphSAGE, Graph Attention Networks, and a novel hierarchical GNN that incorporates community structure as an inductive bias. Experiments on the Facebook, Twitter, and Reddit datasets demonstrate that our hierarchical model outperforms baseline GNN methods by 6.2% on modularity-based community detection and 4.8% on link prediction AUC. We also analyse the scalability of our approach to graphs with millions of nodes.",
        "keywords": "graph neural network, social network, community detection, link prediction, GNN, GraphSAGE, GAT"
    },
    {
        "title": "Explainable AI for Credit Scoring in Financial Services",
        "abstract": "Machine learning models used in credit scoring must be interpretable to comply with financial regulations and maintain customer trust. This paper evaluates explainability techniques including SHAP, LIME, and integrated gradients applied to gradient boosting models trained on credit bureau data. We propose a hybrid approach combining local and global explanations to provide actionable feedback to loan applicants while enabling regulatory compliance. A user study with 45 loan officers evaluates the comprehensibility and usefulness of generated explanations. Results indicate that SHAP-based explanations significantly improve decision-making confidence compared to black-box model outputs.",
        "keywords": "explainable AI, SHAP, LIME, credit scoring, fairness, interpretability, gradient boosting, XAI"
    },
    {
        "title": "Reinforcement Learning for Autonomous Robot Navigation in Dynamic Environments",
        "abstract": "Autonomous robot navigation in dynamic and unstructured environments remains a challenging open problem. This paper proposes a deep reinforcement learning approach using Proximal Policy Optimisation for robot navigation that handles moving obstacles and partial observability. We integrate LIDAR sensor readings and RGB-D camera data in a multi-modal observation space and train in a ROS Gazebo simulation environment. Transfer learning from simulation to real hardware is evaluated using a TurtleBot3 platform. Our agent achieves a 94% task success rate in simulation and 87% on the physical robot, outperforming classical navigation stacks in cluttered dynamic scenarios.",
        "keywords": "reinforcement learning, robot navigation, PPO, autonomous systems, LIDAR, simulation to real, ROS"
    },
    {
        "title": "Sentiment Analysis of Social Media Data Using BERT Fine-Tuning",
        "abstract": "Social media platforms generate massive volumes of opinionated text that contains valuable signals for business intelligence and public health monitoring. This paper fine-tunes BERT and its multilingual variant mBERT for sentiment analysis on Twitter and Reddit datasets spanning five languages. We investigate domain adaptation strategies including continued pre-training on unlabelled social media corpora and task-adaptive fine-tuning. A data augmentation pipeline using back-translation improves performance in low-resource language settings. Our best model achieves 93.4% accuracy on the SST-2 benchmark and 89.1% F1 on a multilingual sentiment dataset, outperforming prior RNN-based baselines.",
        "keywords": "sentiment analysis, BERT, social media, Twitter, fine-tuning, NLP, multilingual, text classification"
    },
    {
        "title": "Blockchain-Based Supply Chain Transparency and Traceability System",
        "abstract": "Supply chain fraud and counterfeiting cause billions of dollars in losses annually. This paper proposes a blockchain-based system for end-to-end supply chain transparency using Ethereum smart contracts and IPFS for decentralised storage. Each product is assigned a non-fungible token that records its provenance, handling conditions, and custody transfers immutably on the blockchain. We implement consensus using Proof of Authority for permissioned supply chain networks and evaluate throughput, latency, and storage cost. A case study in pharmaceutical supply chain traceability demonstrates that our system reduces verification time by 78% compared to traditional paper-based methods.",
        "keywords": "blockchain, supply chain, smart contracts, Ethereum, traceability, NFT, IPFS, decentralised"
    },
    {
        "title": "A Comparative Study of Object Detection Algorithms for Autonomous Driving",
        "abstract": "Object detection is a safety-critical component of autonomous driving perception systems. This paper benchmarks state-of-the-art object detection algorithms including YOLOv8, Faster R-CNN, DETR, and CenterPoint on the KITTI and nuScenes autonomous driving datasets. We evaluate both 2D image-based detection and 3D LiDAR-based detection, analysing performance trade-offs between accuracy, inference speed, and computational cost. Fusion approaches combining camera and LiDAR inputs are also compared. Results indicate that transformer-based detectors achieve superior accuracy at the cost of higher latency, making YOLOv8 more suitable for real-time deployment on embedded automotive hardware.",
        "keywords": "object detection, autonomous driving, YOLO, LiDAR, sensor fusion, computer vision, DETR, real-time"
    },
    {
        "title": "Quantum Machine Learning for Optimisation Problems",
        "abstract": "Quantum computing offers theoretical advantages for certain optimisation and machine learning tasks. This paper investigates variational quantum algorithms for solving combinatorial optimisation problems including the travelling salesman problem and graph colouring. We implement the Quantum Approximate Optimisation Algorithm and a variational quantum classifier using Qiskit on IBM quantum hardware. Performance is compared against classical solvers including simulated annealing and genetic algorithms on problem instances of increasing size. While current noisy intermediate-scale quantum devices show limited advantage, we identify problem structures where quantum approaches demonstrate promising scaling behaviour.",
        "keywords": "quantum computing, QAOA, variational quantum, optimisation, Qiskit, machine learning, quantum advantage"
    },
    {
        "title": "Speech Emotion Recognition Using Convolutional and Recurrent Neural Networks",
        "abstract": "Automatic speech emotion recognition has applications in healthcare, customer service, and human-computer interaction. This paper proposes a hybrid CNN-LSTM architecture that processes mel spectrogram features extracted from speech signals. We apply data augmentation techniques including pitch shifting, time stretching, and noise injection to address the scarcity of labelled emotional speech data. The model is evaluated on the RAVDESS, CREMA-D, and IEMOCAP datasets. Our architecture achieves 84.3% weighted accuracy on RAVDESS, outperforming standalone CNN and LSTM baselines. We also analyse the contribution of different feature types including MFCC, chroma, and spectral contrast.",
        "keywords": "speech emotion recognition, CNN, LSTM, mel spectrogram, MFCC, audio processing, deep learning"
    },
    {
        "title": "Usability Evaluation of E-Government Portals Using the System Usability Scale",
        "abstract": "E-government portals serve as primary digital interfaces between citizens and public services, yet many suffer from poor usability. This paper evaluates the usability of fifteen national e-government portals using the System Usability Scale, heuristic evaluation, and eye-tracking studies with 60 participants. We identify common usability failures including inconsistent navigation, poor error messaging, and inaccessible design for elderly users. A redesign framework based on ISO 9241-11 usability standards is proposed and validated through a controlled experiment showing a 22-point average SUS score improvement. Guidelines for accessible e-government interface design are derived from the findings.",
        "keywords": "usability, SUS, e-government, HCI, eye tracking, accessibility, user experience, interface design"
    },
    {
        "title": "Recommendation System Using Matrix Factorisation and Deep Learning",
        "abstract": "Collaborative filtering recommendation systems suffer from the cold-start problem and data sparsity in practice. This paper proposes a neural collaborative filtering model that combines matrix factorisation with multi-layer perceptrons to capture both linear and non-linear user-item interaction patterns. We augment user and item embeddings with side information including demographic features and item metadata. The model is trained and evaluated on the MovieLens 1M, Amazon Product, and Yelp datasets. Results show 8.3% improvement in NDCG@10 over vanilla matrix factorisation and 4.1% over LightGCN. A hybrid content-based fallback addresses cold-start users effectively.",
        "keywords": "recommendation system, collaborative filtering, matrix factorisation, neural network, cold start, embeddings"
    },
    {
        "title": "Edge Computing Architecture for Real-Time Video Analytics",
        "abstract": "Centralised cloud processing of video streams from surveillance and smart city cameras introduces unacceptable latency for real-time analytics applications. This paper proposes an edge computing architecture that partitions deep learning inference workloads between edge nodes and the cloud based on content complexity and network conditions. A lightweight MobileNetV3 model runs on-device for initial object detection, with complex scenes offloaded to cloud-hosted models via adaptive bitrate streaming. We evaluate end-to-end latency, bandwidth consumption, and detection accuracy across a testbed of twelve edge nodes. Results demonstrate 67% latency reduction compared to cloud-only processing.",
        "keywords": "edge computing, video analytics, real-time, object detection, MobileNet, cloud, latency, smart city"
    },
    {
        "title": "Gene Expression Analysis Using Deep Learning for Cancer Subtype Classification",
        "abstract": "Cancer subtype classification from gene expression data is critical for personalised treatment planning. This paper applies deep learning to RNA-seq gene expression profiles from The Cancer Genome Atlas to classify breast cancer, lung cancer, and colon cancer subtypes. We compare autoencoder-based dimensionality reduction with PCA preprocessing as input to a deep neural network classifier. Survival analysis is performed to validate the clinical relevance of predicted subtypes. Our deep learning pipeline achieves 96.2% classification accuracy on held-out test samples and identifies biologically meaningful gene modules associated with each cancer subtype.",
        "keywords": "bioinformatics, gene expression, cancer classification, deep learning, RNA-seq, TCGA, genomics"
    },
    {
        "title": "Smart Home Energy Management Using Reinforcement Learning",
        "abstract": "Residential energy consumption accounts for a significant fraction of global electricity demand. This paper proposes a reinforcement learning agent for smart home energy management that optimises appliance scheduling, battery storage, and grid interaction under dynamic electricity pricing. The environment is modelled as a Markov decision process with states including occupancy, weather forecasts, and real-time energy prices. A Deep Q-Network agent is trained in a simulated smart home environment and evaluated against rule-based and model predictive control baselines. Our agent reduces monthly electricity costs by 23% while maintaining occupant comfort constraints.",
        "keywords": "smart home, energy management, reinforcement learning, DQN, IoT, demand response, optimisation"
    },
    {
        "title": "Automated Code Review Using Large Language Models",
        "abstract": "Manual code review is time-consuming and inconsistent across development teams. This paper investigates the use of large language models for automated code review, focusing on bug detection, security vulnerability identification, and code quality assessment. We fine-tune CodeBERT and GPT-4 on a dataset of 120,000 annotated pull request comments from GitHub. A retrieval-augmented generation approach incorporates project-specific coding standards into the review process. Evaluation on the CodeReviewer benchmark shows our system agrees with human reviewers 81% of the time on actionable review comments, significantly reducing review time in a controlled developer study.",
        "keywords": "code review, large language models, software engineering, LLM, CodeBERT, GPT, static analysis"
    },
    {
        "title": "Privacy-Preserving Data Publishing Using Differential Privacy",
        "abstract": "Publishing datasets for research while protecting individual privacy requires careful application of formal privacy mechanisms. This paper implements and evaluates differential privacy techniques for tabular data publishing including the Laplace mechanism, Gaussian mechanism, and the exponential mechanism for categorical attributes. We evaluate the privacy-utility trade-off on the US Census and UCI Adult datasets by measuring the accuracy of downstream classification models trained on privatised data. A composition framework is proposed for managing privacy budgets across multiple data releases. Results demonstrate that epsilon values below 1.0 provide strong privacy with less than 7% accuracy degradation.",
        "keywords": "differential privacy, data publishing, privacy, Laplace mechanism, epsilon, privacy budget, anonymisation"
    },
    {
        "title": "Multi-Modal Learning for Visual Question Answering",
        "abstract": "Visual question answering requires joint understanding of image content and natural language questions. This paper proposes a multi-modal transformer architecture that fuses visual features from a pre-trained ViT encoder with text features from BERT using cross-attention layers. We introduce a contrastive pre-training objective that aligns visual and textual representations on the Conceptual Captions dataset before fine-tuning on VQA v2 and GQA benchmarks. Our model achieves 74.8% accuracy on VQA v2, outperforming VisualBERT and LXMERT baselines. Ablation studies confirm the contribution of cross-modal attention and contrastive pre-training to overall performance.",
        "keywords": "visual question answering, multi-modal, transformer, BERT, ViT, cross-attention, computer vision, NLP"
    },
    {
        "title": "Anomaly Detection in Industrial IoT Using Autoencoders",
        "abstract": "Detecting equipment failures and anomalies in industrial manufacturing settings is essential for predictive maintenance. This paper applies variational autoencoders and convolutional autoencoders to time-series sensor data from industrial machinery including vibration, temperature, and current signals. We investigate the effect of window size, latent space dimensionality, and reconstruction threshold on detection performance. The system is evaluated on the SKAB and SMAP datasets as well as real-world data from a semiconductor manufacturing facility. Our variational autoencoder achieves an F1 score of 0.91 on held-out anomaly sequences, with a mean detection latency of 1.3 seconds.",
        "keywords": "anomaly detection, autoencoder, IoT, predictive maintenance, time series, VAE, industrial, sensor data"
    },
    {
        "title": "Hate Speech Detection on Social Media Using Transformer Models",
        "abstract": "The automated detection of hate speech is essential for maintaining safe online environments. This paper fine-tunes RoBERTa, HateBERT, and a novel domain-adapted transformer on hate speech datasets from Twitter, Reddit, and Facebook. We address the challenge of implicit hate speech that does not contain explicit slurs but conveys discriminatory meaning through context. A hierarchical classification scheme distinguishes between hate speech, offensive language, and benign content. Our domain-adapted model achieves 89.3% F1 on the HatEval benchmark, and we conduct error analysis to identify categories of misclassified examples and propose mitigation strategies.",
        "keywords": "hate speech detection, NLP, transformer, RoBERTa, social media, text classification, moderation"
    },
    {
        "title": "Transfer Learning for Low-Resource Language Machine Translation",
        "abstract": "Neural machine translation systems require large parallel corpora that are unavailable for most of the world's languages. This paper applies transfer learning from high-resource language pairs to improve translation quality for low-resource African and Southeast Asian languages. We evaluate multilingual pre-training strategies using mBART and mT5 and investigate vocabulary overlap as a predictor of transfer effectiveness. Back-translation is used to augment parallel data for target low-resource pairs. Results on the FLoRes-200 benchmark show average BLEU score improvements of 8.4 points over bilingual baselines for our target low-resource language pairs.",
        "keywords": "machine translation, transfer learning, low-resource, mBART, multilingual, NLP, BLEU, back-translation"
    },
    {
        "title": "Secure Multi-Party Computation for Privacy-Preserving Machine Learning",
        "abstract": "Training machine learning models on sensitive data distributed across multiple organisations requires privacy-preserving computation protocols. This paper implements secure multi-party computation protocols including secret sharing and homomorphic encryption for privacy-preserving logistic regression and neural network training. We evaluate communication overhead and computational cost on the MNIST and UCI Heart Disease datasets. A hybrid approach combining MPC with federated learning reduces communication rounds while maintaining security guarantees. Our framework achieves model accuracy within 1.2% of plaintext training while providing cryptographic privacy guarantees against honest-but-curious adversaries.",
        "keywords": "secure multi-party computation, homomorphic encryption, privacy, federated learning, cryptography, MPC"
    },
    {
        "title": "Real-Time Lane Detection for Autonomous Vehicles Using Deep Learning",
        "abstract": "Reliable lane detection is a fundamental requirement for autonomous vehicle safety systems. This paper proposes a lightweight lane detection architecture based on ENet with a novel row-wise anchor representation that enables real-time inference at 120 FPS on embedded automotive hardware. We train on the CULane and TuSimple lane detection benchmarks and evaluate performance under challenging conditions including rain, night driving, and lane occlusion. Data augmentation strategies including synthetic fog and rain injection improve robustness. Our model achieves 96.1% F1 on TuSimple while meeting the latency requirements of automotive safety standards.",
        "keywords": "lane detection, autonomous driving, deep learning, real-time, ENet, embedded systems, computer vision"
    },
    {
        "title": "Knowledge Graph Embedding for Link Prediction and Entity Classification",
        "abstract": "Knowledge graphs store structured world knowledge but suffer from incompleteness. This paper evaluates knowledge graph embedding methods including TransE, RotatE, ComplEx, and a novel relation-aware graph attention network for link prediction and entity type classification. We train and evaluate on FB15k-237, WN18RR, and a biomedical knowledge graph derived from UMLS. Our relation-aware GAT model achieves state-of-the-art MRR on FB15k-237 and demonstrates strong performance on the biomedical graph for drug-disease relationship prediction. We also investigate the interpretability of learned relation embeddings for knowledge graph reasoning.",
        "keywords": "knowledge graph, link prediction, TransE, graph neural network, embedding, entity classification, reasoning"
    },
    {
        "title": "Convolutional Neural Networks for EEG-Based Brain-Computer Interfaces",
        "abstract": "Brain-computer interfaces enable direct communication between the human brain and external devices, with applications for paralysed patients and neurological rehabilitation. This paper proposes a compact CNN architecture for decoding motor imagery signals from EEG recordings. We apply frequency band filtering, common spatial pattern preprocessing, and depthwise separable convolutions to reduce model complexity. The system is evaluated on the BCI Competition IV datasets 2a and 2b. Our model achieves 78.4% four-class classification accuracy using only 0.3 seconds of EEG data, meeting real-time BCI requirements. Cross-subject transfer learning is explored to reduce calibration time.",
        "keywords": "brain-computer interface, EEG, motor imagery, CNN, signal processing, transfer learning, BCI"
    },
    {
        "title": "Scalable Microservices Architecture for Cloud-Native Applications",
        "abstract": "Monolithic application architectures limit scalability and agility in modern cloud deployments. This paper presents a case study of migrating a large-scale e-commerce platform from a monolithic architecture to microservices using Docker containers and Kubernetes orchestration. We document the decomposition strategy, API gateway design, service mesh implementation using Istio, and the CI/CD pipeline built with GitHub Actions. Performance evaluation under simulated Black Friday traffic patterns demonstrates 340% throughput improvement and 99.97% availability. We also analyse failure patterns and resilience strategies including circuit breakers, retries, and bulkhead patterns.",
        "keywords": "microservices, Kubernetes, Docker, cloud computing, scalability, CI/CD, service mesh, architecture"
    },
    {
        "title": "Natural Language Generation for Automated Report Writing",
        "abstract": "Automated report generation from structured data has applications in finance, medicine, and journalism. This paper fine-tunes T5 and GPT-3 for generating natural language summaries from tabular financial data and clinical test results. We introduce a faithfulness evaluation metric that measures factual consistency between generated text and source tables, addressing hallucination in neural generation models. A human evaluation study with domain experts assesses fluency, accuracy, and completeness of generated reports. Our T5-based system achieves the highest faithfulness score while GPT-3 produces more fluent text, motivating a hybrid reranking approach.",
        "keywords": "natural language generation, NLG, GPT, T5, report generation, faithfulness, hallucination, NLP"
    },
    {
        "title": "Deep Reinforcement Learning for Stock Trading Strategy Optimisation",
        "abstract": "Algorithmic trading strategies that adapt to changing market conditions require sophisticated decision-making under uncertainty. This paper applies deep reinforcement learning to develop trading agents for stock and cryptocurrency markets. We frame portfolio management as a partially observable Markov decision process and train Proximal Policy Optimisation and Soft Actor-Critic agents on historical price, volume, and technical indicator features. Risk-adjusted reward functions incorporating Sharpe ratio and maximum drawdown constraints are proposed. Backtesting on S&P 500 and Bitcoin historical data shows our PPO agent achieves a Sharpe ratio of 1.87, outperforming buy-and-hold and moving average baselines.",
        "keywords": "reinforcement learning, stock trading, PPO, portfolio management, financial AI, deep learning, Sharpe ratio"
    },
    {
        "title": "Adversarial Robustness of Deep Neural Networks: Attacks and Defences",
        "abstract": "Deep neural networks are vulnerable to adversarial examples — imperceptible input perturbations that cause misclassification. This paper surveys adversarial attack methods including FGSM, PGD, CW, and AutoAttack, and evaluates defence strategies including adversarial training, certified defences, and input preprocessing on CIFAR-10, ImageNet, and a medical imaging dataset. We analyse the trade-off between clean accuracy and adversarial robustness across defence methods. Our experiments show that adversarial training with PGD remains the most reliable defence despite reducing clean accuracy by 8%. We also evaluate the transferability of adversarial examples across model architectures.",
        "keywords": "adversarial robustness, deep learning, FGSM, PGD, adversarial training, neural network, security, defence"
    },
    {
        "title": "Automated Machine Learning for Tabular Data Classification",
        "abstract": "AutoML systems aim to democratise machine learning by automating model selection, hyperparameter optimisation, and feature engineering. This paper evaluates AutoML frameworks including Auto-Sklearn, TPOT, H2O AutoML, and TabPFN on the AutoML Benchmark suite of 71 tabular classification datasets. We analyse the performance profiles of each system across dataset size, dimensionality, and class balance. A novel meta-learning approach that warm-starts hyperparameter search using dataset characteristics reduces optimisation time by 43%. Results show that ensemble-based AutoML methods consistently outperform single-model approaches on large and medium-sized datasets.",
        "keywords": "AutoML, hyperparameter optimisation, model selection, tabular data, meta-learning, classification, ensemble"
    },
    {
        "title": "Emotion Recognition from Facial Expressions Using Vision Transformers",
        "abstract": "Automatic facial expression recognition has applications in affective computing, mental health monitoring, and human-robot interaction. This paper applies Vision Transformers with data augmentation and label smoothing for facial action unit detection and discrete emotion classification. We address the challenge of dataset bias by training on a combination of lab-controlled datasets including CK+ and AffectNet and in-the-wild data from RAF-DB. A multi-task learning objective jointly predicts action units and discrete emotions. Our ViT-based model achieves 91.2% accuracy on CK+ and 66.4% on the more challenging AffectNet, establishing new state-of-the-art results.",
        "keywords": "facial expression recognition, vision transformer, emotion recognition, affective computing, ViT, action units"
    },
    {
        "title": "Cybersecurity Threat Intelligence Using NLP and Knowledge Graphs",
        "abstract": "The volume of cybersecurity threat reports published daily exceeds human capacity for manual analysis. This paper presents an NLP pipeline for automated extraction of threat intelligence from unstructured text sources including vulnerability databases, security blogs, and dark web forums. Named entity recognition identifies threat actors, malware families, and attack techniques, which are linked into a cybersecurity knowledge graph using relation extraction. Graph-based reasoning enables proactive threat prediction by identifying patterns in attack campaigns. Evaluation on the MITRE ATT&CK framework demonstrates 87.4% entity recognition F1 and 79.1% relation extraction accuracy.",
        "keywords": "cybersecurity, threat intelligence, NLP, knowledge graph, NER, relation extraction, MITRE ATT&CK"
    },
    {
        "title": "Lightweight Neural Architecture Search for Mobile Devices",
        "abstract": "Deploying accurate deep learning models on mobile devices requires architectures optimised for both accuracy and computational efficiency. This paper proposes a hardware-aware neural architecture search method that optimises for latency on mobile CPUs and NPUs in addition to classification accuracy. We use a differentiable NAS approach based on DARTS extended with a multi-objective Pareto optimisation over accuracy and hardware latency. Searched architectures on ImageNet achieve 78.3% top-1 accuracy with 4.2ms latency on a Snapdragon 888 SoC, outperforming MobileNetV3 and EfficientNet-Lite at equivalent latency budgets.",
        "keywords": "neural architecture search, NAS, mobile, efficiency, DARTS, hardware-aware, deep learning, MobileNet"
    },
    {
        "title": "Fake News Detection Using Graph-Based Document Representations",
        "abstract": "The spread of misinformation on social media platforms has significant societal consequences. This paper models news articles and their social propagation patterns as heterogeneous graphs and applies graph neural networks for fake news detection. Nodes represent articles, users, and social accounts, while edges encode sharing and reply relationships. We combine document-level text features from RoBERTa with graph-structural features in a unified classification framework. Evaluation on the FakeNewsNet and LIAR datasets shows 89.6% accuracy and 87.3% F1, outperforming text-only baselines by 11.2%. We also analyse the importance of network structure versus content for detection.",
        "keywords": "fake news detection, graph neural network, misinformation, RoBERTa, social network, NLP, propagation"
    },
    {
        "title": "Personalised Learning Path Recommendation in E-Learning Platforms",
        "abstract": "Adaptive e-learning systems must recommend personalised learning sequences that match individual learner knowledge states and preferences. This paper proposes a knowledge tracing model based on transformer architecture that tracks learner proficiency across knowledge concepts over time. The model informs a reinforcement learning agent that selects optimal next learning activities to maximise knowledge gain. Experiments on the EdNet and ASSISTments datasets demonstrate that our adaptive system improves learning outcomes by 18% compared to fixed curriculum baselines. A/B testing with real learners on an online platform confirms the practical effectiveness of personalised recommendations.",
        "keywords": "e-learning, recommendation system, knowledge tracing, reinforcement learning, personalisation, transformer"
    },
    {
        "title": "3D Point Cloud Processing for Indoor Scene Understanding",
        "abstract": "Understanding indoor 3D environments from LiDAR and RGB-D sensor data is essential for robotics and augmented reality applications. This paper proposes a 3D point cloud processing pipeline for semantic segmentation and object detection in indoor scenes. We apply PointNet++ and VoxNet architectures with a novel multi-scale feature aggregation module that captures local and global geometric structure. The system is trained and evaluated on the ScanNet and S3DIS indoor scene datasets. Our multi-scale model achieves 68.4% mean IoU on ScanNet semantic segmentation, and we demonstrate real-time deployment on a mobile robot platform for obstacle avoidance.",
        "keywords": "point cloud, 3D, indoor scene, LiDAR, PointNet, semantic segmentation, robotics, depth sensor"
    },
    {
        "title": "Automated Hyperparameter Tuning Using Bayesian Optimisation",
        "abstract": "Hyperparameter selection significantly affects the performance of machine learning models but is often performed manually or by grid search, which is computationally expensive. This paper evaluates Bayesian optimisation approaches including Gaussian process surrogates, Tree Parzen Estimators, and multi-fidelity optimisation with early stopping for hyperparameter tuning of neural networks and gradient boosting models. We benchmark on a suite of 20 classification and regression tasks from the OpenML repository. Our multi-fidelity TPE approach reduces tuning wall-clock time by 61% compared to random search while achieving equivalent or better final model performance on 17 out of 20 tasks.",
        "keywords": "hyperparameter tuning, Bayesian optimisation, AutoML, Gaussian process, neural network, machine learning"
    },
    {
        "title": "Named Entity Recognition for Clinical Text Using Domain-Adapted BERT",
        "abstract": "Clinical text in electronic health records contains rich medical information but presents unique NLP challenges including non-standard abbreviations, clinical jargon, and fragmented syntax. This paper domain-adapts BERT using continued pre-training on 500,000 de-identified clinical notes and fine-tunes for named entity recognition of clinical entities including diseases, medications, dosages, and procedures. We evaluate on the n2c2 2018 shared task and the i2b2 clinical NLP benchmark. Our ClinicalBERT model achieves 90.7% F1 for medication extraction and 88.3% for disease entity recognition, outperforming general-domain BERT by 5.4% on average across entity types.",
        "keywords": "clinical NLP, named entity recognition, BERT, EHR, medical text, healthcare informatics, NER"
    },
    {
        "title": "Self-Supervised Learning for Visual Representation Without Labels",
        "abstract": "Obtaining large labelled datasets for supervised visual learning is expensive and time-consuming. Self-supervised learning methods learn visual representations from unlabelled images using pretext tasks and contrastive objectives. This paper evaluates SimCLR, MoCo, BYOL, and DINO on image classification, object detection, and semantic segmentation downstream tasks after pre-training on ImageNet without labels. We investigate the effect of data augmentation strategies, projection head design, and training duration on representation quality. DINO features pre-trained on ImageNet achieve 79.1% linear probe accuracy, demonstrating that self-supervised representations can approach supervised pre-training quality.",
        "keywords": "self-supervised learning, contrastive learning, SimCLR, DINO, visual representation, computer vision, labels"
    },
    {
        "title": "Text-to-SQL Generation Using Pre-Trained Language Models",
        "abstract": "Converting natural language questions to SQL queries enables non-technical users to query databases interactively. This paper fine-tunes T5 and BART for text-to-SQL generation on the Spider and WikiSQL benchmarks, incorporating schema linking and value matching as auxiliary tasks. A constrained decoding approach ensures syntactic validity of generated SQL. We evaluate cross-database generalisation to unseen database schemas. Our best model achieves 72.3% execution accuracy on the Spider benchmark, approaching human performance on simple queries. We conduct error analysis categorising failures by SQL clause type and query complexity.",
        "keywords": "text-to-SQL, natural language processing, SQL generation, T5, BART, database, question answering, NLP"
    },
    {
        "title": "Wearable Sensor-Based Human Activity Recognition Using Deep Learning",
        "abstract": "Human activity recognition from wearable inertial measurement units has applications in health monitoring, sports performance analysis, and elderly care. This paper proposes a temporal convolutional network for activity recognition from accelerometer and gyroscope signals collected by smartwatch and smartphone sensors. We apply windowed segmentation, z-score normalisation, and a channel attention mechanism that weights sensor axes by activity relevance. The model is evaluated on the UCI HAR, WISDM, and MHealth datasets. Our attention-augmented TCN achieves 97.2% accuracy on UCI HAR and demonstrates strong cross-subject generalisation, with a model size of only 180KB suitable for on-device deployment.",
        "keywords": "human activity recognition, wearable sensors, deep learning, accelerometer, TCN, health monitoring, IoT"
    },
    {
        "title": "Distributed Ledger Technology for Electronic Voting Systems",
        "abstract": "Electronic voting systems must provide verifiability, anonymity, and resistance to manipulation. This paper proposes a blockchain-based e-voting system using Hyperledger Fabric permissioned blockchain with zero-knowledge proof voter authentication. Votes are encrypted using homomorphic encryption enabling tallying without decrypting individual ballots. Smart contracts enforce voting rules and eligibility checks. Security analysis demonstrates resistance to double voting, ballot stuffing, and coercion attacks. A usability study with 120 participants compares the proposed system against paper balloting and a centralised e-voting system on ease of use and trust measures.",
        "keywords": "blockchain, e-voting, Hyperledger, zero-knowledge proof, homomorphic encryption, smart contracts, security"
    },
    {
        "title": "Neural Machine Translation with Attention for Low-Resource Languages",
        "abstract": "Neural machine translation has achieved impressive results for high-resource language pairs but struggles for languages with limited parallel text. This paper investigates attention mechanism variants and pre-training strategies for improving NMT quality for Swahili, Malay, and Bengali. We compare Bahdanau attention, multi-head attention, and a novel hierarchical attention that operates at both word and sentence levels. Monolingual data is leveraged through back-translation and cross-lingual transfer from related high-resource languages. Our hierarchical attention model improves BLEU scores by an average of 6.2 points across the three target languages compared to standard transformer baselines.",
        "keywords": "neural machine translation, attention mechanism, low-resource NLP, Malay, transfer learning, BLEU, transformer"
    },
    {
        "title": "Privacy Risk Assessment in Smart City Data Collection Systems",
        "abstract": "Smart city infrastructure collects vast quantities of data from cameras, environmental sensors, and connected vehicles, raising significant privacy concerns. This paper develops a privacy risk assessment framework for smart city data systems based on the GDPR data minimisation principle and ISO 29101 privacy architecture. We model data flows using privacy threat modelling and evaluate k-anonymity, l-diversity, and t-closeness guarantees on publicly shared smart city datasets from Singapore, Amsterdam, and Barcelona. A privacy impact assessment tool is implemented and validated with city planners. Results identify location data and mobility patterns as highest-risk data categories.",
        "keywords": "smart city, privacy, GDPR, k-anonymity, data minimisation, IoT, risk assessment, surveillance"
    },
    {
        "title": "Continual Learning for Neural Networks Without Catastrophic Forgetting",
        "abstract": "Neural networks suffer from catastrophic forgetting when trained sequentially on multiple tasks, losing performance on earlier tasks as new ones are learned. This paper evaluates continual learning strategies including elastic weight consolidation, progressive neural networks, and replay-based methods on the Split MNIST, Permuted MNIST, and Split CIFAR-100 benchmarks. We propose a hybrid approach combining experience replay with selective weight consolidation that achieves strong performance across all tasks. Our method retains 94.1% of initial task performance after learning ten sequential tasks, compared to 67.3% for fine-tuning without any continual learning mechanism.",
        "keywords": "continual learning, catastrophic forgetting, elastic weight consolidation, replay, neural network, multi-task"
    },
    {
        "title": "Secure Aggregation Protocols for Federated Learning",
        "abstract": "Federated learning aggregates model updates from distributed clients, but the aggregation server may infer sensitive information from individual updates. This paper implements and evaluates secure aggregation protocols that allow the server to compute the sum of client model updates without observing individual gradients. We compare Bonawitz et al. secure aggregation, SMPC-based aggregation, and a lightweight additive masking scheme on the CIFAR-10 and LEAF federated benchmarks. Communication overhead, computational cost, and dropout tolerance are analysed across 100 and 1000 client settings. Our lightweight masking scheme reduces communication cost by 73% compared to full SMPC with negligible accuracy loss.",
        "keywords": "federated learning, secure aggregation, privacy, SMPC, gradient privacy, distributed learning, cryptography"
    },
    {
        "title": "Aspect-Based Sentiment Analysis for Product Review Mining",
        "abstract": "Product reviews contain fine-grained opinions about specific aspects such as battery life, camera quality, and customer service that aggregate sentiment analysis cannot capture. This paper proposes an aspect-based sentiment analysis system using a dual-encoder transformer that jointly detects aspect terms and their associated sentiment polarities. We train on the SemEval 2014 and 2016 ABSA datasets covering restaurant and laptop reviews. A cross-domain evaluation tests generalisation from restaurant reviews to electronics and hotel domains. Our model achieves 87.4% F1 for aspect term extraction and 82.1% for sentiment polarity classification, outperforming prior graph-based and RNN approaches.",
        "keywords": "aspect-based sentiment analysis, NLP, product reviews, transformer, opinion mining, ABSA, sentiment"
    },
    {
        "title": "Multi-Agent Reinforcement Learning for Traffic Signal Control",
        "abstract": "Adaptive traffic signal control can significantly reduce urban congestion compared to fixed-timing signal plans. This paper applies multi-agent reinforcement learning where each intersection is controlled by an independent agent that observes local queue lengths and coordinates with neighbouring agents through a communication protocol. We implement IPPO and MAPPO algorithms and evaluate on the SUMO traffic simulation environment across four urban road network configurations. Our coordinated MAPPO approach reduces average vehicle waiting time by 34% and total travel time by 28% compared to fixed-timing baselines, with convergence achieved within 500 training episodes.",
        "keywords": "multi-agent reinforcement learning, traffic control, MAPPO, SUMO, urban computing, autonomous systems"
    },
]


def seed():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    print("Seeding 20 reviewers...")
    for r in REVIEWERS:
        existing_user = conn.execute(
            "SELECT id FROM users WHERE email = ?", (r["email"],)
        ).fetchone()

        if existing_user:
            user_id = existing_user["id"]
            print(f"  Reviewer already exists: {r['name']}")
        else:
            cursor = conn.execute("""
                INSERT INTO users (name, email, password, role)
                VALUES (?, ?, ?, 'reviewer')
            """, (r["name"], r["email"],
                  generate_password_hash("reviewer123")))
            user_id = cursor.lastrowid
            print(f"  Created reviewer: {r['name']}")

        existing_profile = conn.execute(
            "SELECT id FROM reviewer_profiles WHERE user_id = ?", (user_id,)
        ).fetchone()

        if not existing_profile:
            conn.execute("""
                INSERT INTO reviewer_profiles
                    (user_id, research_areas, expertise_keywords, biography)
                VALUES (?, ?, ?, ?)
            """, (user_id, r["research_areas"],
                  r["expertise_keywords"], r["biography"]))

    print("\nSeeding 50 articles...")
    for a in ARTICLES:
        existing = conn.execute(
            "SELECT id FROM articles WHERE title = ?", (a["title"],)
        ).fetchone()
        if existing:
            print(f"  Article already exists: {a['title'][:50]}...")
        else:
            conn.execute("""
                INSERT INTO articles (title, abstract, keywords, submission_date)
                VALUES (?, ?, ?, '2026-01-15')
            """, (a["title"], a["abstract"], a["keywords"]))
            print(f"  Added: {a['title'][:50]}...")

    conn.commit()
    conn.close()
    print("\nDone. 20 reviewers and 50 articles seeded.")
    print("All reviewer passwords: reviewer123")


if __name__ == "__main__":
    seed()
    
    
    
                                     #[     Done. 20 reviewers and 50 articles seeded.    ]
                                     #[      All reviewer passwords: reviewer123          ]
    