# 🤖 RL Ad Recommender System

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2.0%2B-green?style=for-the-badge&logo=flask&logoColor=white)
![RL](https://img.shields.io/badge/Reinforcement%20Learning-gymnasium-orange?style=for-the-badge)
![MSSQL](https://img.shields.io/badge/Database-MSSQL-red?style=for-the-badge&logo=microsoft-sql-server&logoColor=white)

> A state-of-the-art **Reinforcement Learning** agent aimed at optimizing **Click-Through Rates (CTR)** in a simulated advertising environment.

---

<div align="center">

## 🌍 Language Selection / Dil Seçimi

[**🇬🇧 English**](#english) &nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp; [**🇹🇷 Türkçe**](#türkçe)

</div>

---

<a name="english"></a>
# 🇬🇧 English

## 📖 Overview
This project implements a **Reinforcement Learning (RL)** based recommendation system designed to select the most relevant advertisements for users. By utilizing **Q-Learning** strategies within a custom **OpenAI Gym Environment**, the agent learns from user interactions (clicks, skips, churn) to maximize engagement and minimize user annoyance.

## ✨ Key Features
- **🧠 Advanced RL Agent:** Implements **Q-Learning** with **Epsilon-Greedy** exploration, **Learning Rate Decay**, and **Softmax Exploration** for stable convergence.
- **🌐 Custom Environment:** A realistic simulation environment (`Box` observation space) compatible with OpenAI Gymnasium. It models:
    - User interests and behavior.
    - User "patience" and churn probability.
    - Penalties for repetitive ad serving.
- **📊 Real-time Dashboard:** A **Flask** web application that provides:
    - **Live CTR Plotting:** Watch the agent learn in real-time.
    - **Data Inspection:** View database tables (`Users`, `Ads`, `History`) directly in the browser.
    - **Simulation Control:** Start/Stop the training process via UI.
- **💾 Synthetic Data Generator:** A robust script to generate realistic user personas and ad inventories, stored in an **MSSQL** database.

## 🏗️ Architecture
1.  **Environment (`environment.py`):** Simulates the "World". It observes the current user's active tags and returns a reward based on their reaction to the served ad.
2.  **Agent (`agent.py`):** The "Brain". It maintains a Q-table to estimate the value of serving a specific ad type to a specific user state.
3.  **Database:** MSSQL stores the "State" (User profiles, Ad Inventory) and "History" (Logs).
4.  **Web App (`app.py`):** The "Window". It runs the training loop in a background thread and streams updates to the frontend.

## 🚀 Installation

### Prerequisites
- Python 3.8+
- Microsoft SQL Server (MSSQL)

### Steps
1.  **Clone the Repository:**
    ```bash
    git clone https://github.com/Han-Bayraktar/RL-Project.git
    cd RL-Project
    ```

2.  **Create Virtual Environment:**
    ```bash
    python -m venv venv
    .\venv\Scripts\activate
    ```

3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Database Setup:**
    Ensure your MSSQL server is running and the connection string in `src/db_manager.py` is correct. Then, generate the initial data:
    ```bash
    python src/data_generator.py
    ```

## 🎮 Usage
To start the dashboard and run the simulation:

1.  **Run the Flask App:**
    ```bash
    python src/app.py
    ```
2.  Open your browser and navigate to `http://127.0.0.1:5000`.
3.  Click the **"Start Simulation"** button to begin training.
4.  Observe the CTR graph rising as the agent learns!

---

<a name="türkçe"></a>
# 🇹🇷 Türkçe

## 📖 Genel Bakış
Bu proje, kullanıcılara en uygun reklamları sunmak için tasarlanmış, **Pekiştirmeli Öğrenme (Reinforcement Learning)** tabanlı bir öneri sistemidir. Özel bir **OpenAI Gym Ortamı** içerisinde **Q-Learning** stratejilerini kullanan ajan, kullanıcı etkileşimlerinden (tıklamalar, geçmeler, terk etmeler) öğrenerek etkileşimi maksimize etmeye ve kullanıcı memnuniyetsizliğini minimize etmeye çalışır.

## ✨ Temel Özellikler
- **🧠 Gelişmiş RL Ajanı:** Kararlı bir öğrenme süreci için **Epsilon-Greedy**, **Öğrenme Oranı Azaltma (Decay)** ve **Softmax Keşif** stratejilerini barındıran Q-Learning uygulaması.
- **🌐 Özel Simülasyon Ortamı:** OpenAI Gymnasium ile uyumlu, gerçekçi bir simülasyon ortamı. Şunları modeller:
    - Kullanıcı ilgi alanları ve davranışları.
    - Kullanıcı "sabrı" ve uygulamayı terk etme (churn) olasılığı.
    - Tekrarlayan reklam gösterimleri için cezalandırma mekanizması.
- **📊 Gerçek Zamanlı Panel:** **Flask** tabanlı web arayüzü şunları sunar:
    - **Canlı CTR Grafiği:** Ajanın öğrenme sürecini anlık izleyin.
    - **Veri İnceleme:** Veritabanı tablolarını (`Kullanıcılar`, `Reklamlar`, `Geçmiş`) tarayıcıdan görüntüleyin.
    - **Simülasyon Kontrolü:** Eğitim sürecini UI üzerinden Başlatın/Durdurun.
- **💾 Sentetik Veri Üretici:** Gerçekçi kullanıcı profilleri ve reklam envanteri üreterek **MSSQL** veritabanında saklayan güçlü bir script.

## 🏗️ Mimari
1.  **Ortam (`environment.py`):** "Dünyayı" simüle eder. Mevcut kullanıcının etiketlerini gözlemler ve sunulan reklama verilen tepkiye göre ödül döndürür.
2.  **Ajan (`agent.py`):** "Beyin" görevi görür. Belirli bir kullanıcı durumunda belirli bir reklamı göstermenin değerini tahmin etmek için bir Q-tablosu tutar.
3.  **Veritabanı:** MSSQL, "Durumu" (Kullanıcı profilleri, Reklam Envanteri) ve "Geçmişi" (Loglar) saklar.
4.  **Web Uygulaması (`app.py`):** "Pencere" görevi görür. Eğitim döngüsünü arka planda bir thread olarak çalıştırır ve güncellemeleri ön yüze iletir.

## 🚀 Kurulum

### Gereksinimler
- Python 3.8+
- Microsoft SQL Server (MSSQL)

### Adımlar
1.  **Projeyi Klonlayın:**
    ```bash
    git clone https://github.com/Han-Bayraktar/RL-Project.git
    cd RL-Project
    ```

2.  **Sanal Ortamı Oluşturun:**
    ```bash
    python -m venv venv
    .\venv\Scripts\activate
    ```

3.  **Bağımlılıkları Yükleyin:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Veritabanı Kurulumu:**
    MSSQL sunucunuzun çalıştığından ve `src/db_manager.py` içindeki bağlantı bilgilerinin doğru olduğundan emin olun. Ardından başlangıç verilerini oluşturun:
    ```bash
    python src/data_generator.py
    ```

## 🎮 Kullanım
Paneli başlatmak ve simülasyonu çalıştırmak için:

1.  **Flask Uygulamasını Çalıştırın:**
    ```bash
    python src/app.py
    ```
2.  Tarayıcınızda `http://127.0.0.1:5000` adresine gidin.
3.  Eğitimi başlatmak için **"Start Simulation"** butonuna tıklayın.
4.  Ajan öğrendikçe yükselen CTR grafiğini izleyin!

---
<div align="center">
    <sub>Developed with ❤️ by Han-Bayraktar | © 2025</sub>
</div>
