# Chocolate Analysis Dashboard
The Chocolate Sensory Analysis Dashboard is an interactive web application designed to analyze and visualize consumer preferences based on data collected from a market research study involving 150 respondents and three chocolate products. The application is built using Python and Streamlit

## Dashboard Preview

![Dashboard Preview](assets/dashboard_preview.png)

## Features
### Global Data Filters

The dashboard provides three global filters that dynamically update all four analysis cards. These filters allow users to customize the dataset used for analysis without modifying the underlying source data.

| Filter | Description |
| --- | --- |
| Product | Select one or more chocolate products for analysis. |
| Overall Liking | Filter responses within a specified Overall Liking score range. |
| Purchase Intent | Filter responses within a specified Purchase Intent score range. |

All calculations and visualizations are based on the currently filtered dataset.

### 1. Mean Scores
This card provides a comparison of consumer ratings across the selected products. 

Users can switch between two evaluation metrics:

- **Overall Liking:** Measures how much respondents like each product.
- **Purchase Intent:** Measures respondents' willingness to purchase each product.

### 2. Top Box Percentage

This card displays the percentage of respondents who provided favorable ratings for each product, calculated separately for **Overall Liking** and **Purchase Intent**.

The thresholds for favorable ratings are defined as follows:

| Metric | Rating Scale | Favorable ratings |
| --- | --- | --- |
| Overall Liking | 1–9 | 7, 8, or 9 |
| Purchase Intent | 1–5 | 4 or 5 |

The percentage is calculated separately for each product and evaluation metric using the currently filtered dataset.

### 3. Descriptor Analysis

This card explores consumer perceptions of each chocolate product. For each product and descriptor, the dashboard calculates the percentage of respondents who selected that descriptor to characterize the product.

Users can customize the analysis through the following controls:

- **Sort Order:** Arrange descriptors by their selection percentages in ascending or descending order.
- **Descriptor Selection:** Select specific descriptors to include in the visualization.

### 4. Product Superiority Analysis

This card evaluates whether the product with the highest mean Overall Liking score is statistically superior to both competing products. 

#### Statistical Methodology

1. Calculate the mean Overall Liking score for each product.
2. Identify the product with the highest mean score as the candidate for superiority.
3. Perform two paired, one-tailed t-tests, comparing the candidate product against each of the other two products.
4. Include only respondents who provided valid Overall Liking scores for both products in each respective comparison.
5. Evaluate the statistical significance of each comparison at a significance level of 0.05 (95% confidence level).

#### Decision Criteria

| Result | Condition |
| --- | --- |
| Superior | Both p-values are less than 0.05. |
| Not Superior | At least one p-value is greater than or equal to 0.05. |
| Analysis Unavailable | One or more validation requirements are not satisfied. |

Both p-values are displayed to ensure transparency and allow users to interpret the statistical results.

#### Validation Requirements

To ensure that the statistical tests can be performed, the following conditions must be satisfied:

- Exactly three products must remain in the filtered dataset.
- There must be a unique product with the highest mean Overall Liking score.
- Each pairwise comparison must contain at least two respondents with valid ratings for both products.
- The paired score differences must have non-zero variance in each comparison.

If any of these requirements are not satisfied, the dashboard does not perform the superiority analysis and displays an appropriate message instead.



## Tech Stack

| Technology | Purpose |
| --- | --- |
| Python | Core programming language |
| Streamlit | Interactive web application and user interface |
| Pandas | Data manipulation and analysis |
| SciPy | Statistical hypothesis testing |
| Git | Version control |

## Application Architecture

The application follows an MVC (Model-View-Controller) architecture with an additional Service layer to promote separation of concerns, maintainability, and code reusability.

| Layer | Responsibility |
| --- | --- |
| Model | Manages data access and the underlying dataset. |
| View | Handles the user interface, data presentation, and visualizations. |
| Controller | Coordinates user interactions and communication between layers. |
| Service | Encapsulates business logic, data processing, and statistical calculations. |

This architecture separates analytical logic from the user interface, making the application easier to maintain, test, and extend.

## Project Structure

```text
chocolate_dashboard/
├── assets/
│   └── dashboard_preview.png
├── controller/
│   ├── __init__.py
│   └── controller.py
├── data/
│   └── Junior_Automation_Engineer_Exercise (1).xlsx
├── model/
│   ├── __init__.py
│   └── get_data.py
├── service/
│   ├── __init__.py
│   └── calculate_data.py
├── utils/
│   ├── __init__.py
│   └── logger.py
├── view/
│   ├── __init__.py
│   └── show_data.py
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

Follow the steps below to set up and run the application locally.

### 1. Prerequisites

Ensure that the following software is installed on your machine:

- Python 3.14.8 (tested version)
- pip (Python package manager)
- Git

### 2. Clone the Repository

```bash
git clone https://github.com/lookbua/chocolate_dashboard.git
cd chocolate_dashboard
```

### 3. Create a Virtual Environment

Creating a virtual environment is recommended to isolate
project dependencies and avoid conflicts with other Python projects.

```bash
python -m venv .venv
```

Activate the virtual environment:

**Windows:**

```bash
.venv\Scripts\activate
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

Install all required Python libraries using the
`requirements.txt` file.

```bash
pip install -r requirements.txt
```

### 5. Run the Application

Launch the Streamlit dashboard using the following command:

```bash
streamlit run app.py
```

The application should automatically open in your default web browser.

## Testing

The application uses `pytest` for automated testing and Streamlit's
`AppTest` for application-level integration testing.

### 1. Testing Strategy

The testing strategy covers both individual components and the
integration of the application layers.

| Test | Testing Level | Purpose |
| --- | --- | --- |
| Model Test | Unit Testing | Verifies data loading, input validation, and data transformation. |
| Service Test | Unit Testing | Verifies data filtering and statistical calculations|
| App Test | Integration Testing | Verifies interactions between application layers, widget configurations, filter behavior, and appropriate messages. |

### 2. Run All Tests

From the project root directory, with the virtual environment
activated, execute:

```bash
python -m pytest -v
```

### 3. Run Specific Tests

To run tests for a specific component, use one of the following commands.

**Model Unit Tests**

```bash
python -m pytest test/test_model.py -v
```

**Service Unit Tests**

```bash
python -m pytest test/test_service.py -v
```

**Application Integration Tests**

```bash
python -m pytest test/test_app.py -v
```