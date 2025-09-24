#!/bin/bash

# Flipkart Scraper - Quick Commands Script
# This script contains the most commonly used commands for easy execution

echo "🚀 Flipkart Scraper - Quick Commands"
echo "======================================"

# Activate virtual environment
source venv/bin/activate

# Function to run commands
run_command() {
    echo "Running: $1"
    echo "----------------------------------------"
    eval "$1"
    echo ""
    echo "Press Enter to continue or Ctrl+C to exit..."
    read
}

# Main menu
while true; do
    echo ""
    echo "Select a command to run:"
    echo "1.  Quick laptop search"
    echo "2.  Quick iPhone search"
    echo "3.  Quick mobile phone search"
    echo "4.  Laptop market analysis"
    echo "5.  iPhone market analysis"
    echo "6.  Interactive laptop search"
    echo "7.  Interactive iPhone search"
    echo "8.  Samsung Galaxy search"
    echo "9.  Headphones search"
    echo "10. Smart watch search"
    echo "11. Gaming laptop search"
    echo "12. MacBook search"
    echo "13. OnePlus search"
    echo "14. Xiaomi search"
    echo "15. Bluetooth headphones search"
    echo "16. Power bank search"
    echo "17. Trending products"
    echo "18. Electronics category"
    echo "19. Fashion category"
    echo "20. Bulk scraping"
    echo "21. iPhone 17 models search (comprehensive)"
    echo "22. iPhone 17 Pro Max search"
    echo "23. iPhone 17 Pro search"
    echo "24. iPhone 17 Plus search"
    echo "25. Schedule iPhone automation (6 hours)"
    echo "26. Schedule laptop automation (4 hours)"
    echo "27. Custom search (enter your query)"
    echo "28. Exit"
    echo ""
    read -p "Enter your choice (1-28): " choice

    case $choice in
        1)
            run_command "python3 main.py --mode auto --query 'laptop' --pages 1"
            ;;
        2)
            run_command "python3 main.py --mode auto --query 'iPhone' --pages 1"
            ;;
        3)
            run_command "python3 main.py --mode auto --query 'mobile phone' --pages 1"
            ;;
        4)
            run_command "python3 main.py --mode analyze --query 'laptop' --pages 2"
            ;;
        5)
            run_command "python3 main.py --mode analyze --query 'iPhone' --pages 2"
            ;;
        6)
            run_command "python3 main.py --mode interactive --query 'laptop' --pages 1"
            ;;
        7)
            run_command "python3 main.py --mode interactive --query 'iPhone' --pages 1"
            ;;
        8)
            run_command "python3 main.py --mode auto --query 'Samsung Galaxy' --pages 1"
            ;;
        9)
            run_command "python3 main.py --mode auto --query 'headphones' --pages 1"
            ;;
        10)
            run_command "python3 main.py --mode auto --query 'smart watch' --pages 1"
            ;;
        11)
            run_command "python3 main.py --mode auto --query 'gaming laptop' --pages 1"
            ;;
        12)
            run_command "python3 main.py --mode auto --query 'MacBook' --pages 1"
            ;;
        13)
            run_command "python3 main.py --mode auto --query 'OnePlus' --pages 1"
            ;;
        14)
            run_command "python3 main.py --mode auto --query 'Xiaomi' --pages 1"
            ;;
        15)
            run_command "python3 main.py --mode auto --query 'Bluetooth headphones' --pages 1"
            ;;
        16)
            run_command "python3 main.py --mode auto --query 'power bank' --pages 1"
            ;;
        17)
            run_command "python3 main.py --mode trending"
            ;;
        18)
            run_command "python3 main.py --mode category --category electronics"
            ;;
        19)
            run_command "python3 main.py --mode category --category fashion"
            ;;
        20)
            run_command "python3 main.py --mode bulk"
            ;;
        21)
            run_command "python3 main.py --mode auto --query 'iPhone 17' --pages 2"
            ;;
        22)
            run_command "python3 main.py --mode auto --query 'iPhone 17 Pro Max' --pages 1"
            ;;
        23)
            run_command "python3 main.py --mode auto --query 'iPhone 17 Pro' --pages 1"
            ;;
        24)
            run_command "python3 main.py --mode auto --query 'iPhone 17 Plus' --pages 1"
            ;;
        25)
            run_command "python3 main.py --mode iphone --schedule 6"
            ;;
        26)
            run_command "python3 main.py --mode auto --query 'laptop' --schedule 4"
            ;;
        27)
            read -p "Enter your search query: " custom_query
            run_command "python3 main.py --mode auto --query '$custom_query' --pages 1"
            ;;
        28)
            echo "👋 Goodbye!"
            exit 0
            ;;
        *)
            echo "❌ Invalid choice. Please enter a number between 1-28."
            ;;
    esac
done
