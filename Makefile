.PHONY: sync
sync:
	cd frontend && npm install
	cd server && uv sync

.PHONY: serve
serve:
	cd frontend && npm run dev

.PHONY: dev
dev:
	@echo "🚀 Starting Guesstimation Analysis in development mode..."
	@echo "📱 Frontend: http://localhost:3000"
	@echo "🔧 Backend: http://localhost:8000"
	@echo "🗄️  Database: MongoDB (ensure it's running)"
	@echo ""
	@echo "Voice command examples:"
	@echo "- 'I want to estimate how many people go to movies in India'"
	@echo "- 'Create markdown from this conversation'"
	@echo "- 'Export my analysis'"
	@echo ""
	cd frontend && npm run dev

.PHONY: server
server:
	@echo "🔧 Starting backend server..."
	cd server && uv run server.py

.PHONY: frontend
frontend:
	@echo "📱 Starting frontend development server..."
	cd frontend && npm run dev

.PHONY: build
build:
	@echo "🏗️  Building frontend for production..."
	cd frontend && npm run build

.PHONY: start
start:
	@echo "🚀 Starting production server..."
	cd frontend && npm start

.PHONY: clean
clean:
	@echo "🧹 Cleaning up..."
	cd frontend && rm -rf .next node_modules
	cd server && rm -rf __pycache__ .pytest_cache

.PHONY: setup
setup:
	@echo "⚙️  Setting up Guesstimation Analysis..."
	@echo "📝 Creating .env file if it doesn't exist..."
	@if [ ! -f ".env" ]; then \
		echo "# OpenAI API Configuration" > .env; \
		echo "OPENAI_API_KEY=your_openai_api_key_here" >> .env; \
		echo "" >> .env; \
		echo "# Database Configuration" >> .env; \
		echo "MONGODB_URI=mongodb://localhost:27017" >> .env; \
		echo "DATABASE_NAME=guesstimation_analysis" >> .env; \
		echo "✅ Created .env file. Please update OPENAI_API_KEY with your actual API key."; \
	else \
		echo "✅ .env file already exists."; \
	fi
	@echo "📦 Installing dependencies..."
	$(MAKE) sync
	@echo ""
	@echo "🎉 Setup complete!"
	@echo ""
	@echo "Next steps:"
	@echo "1. Update OPENAI_API_KEY in .env file"
	@echo "2. Start MongoDB (if not already running): mongod"
	@echo "3. Run the application: make dev"
	@echo "4. Open http://localhost:3000 in your browser"
	@echo ""

.PHONY: test
test:
	@echo "🧪 Testing database connection..."
	cd server && uv run test_db.py

.PHONY: help
help:
	@echo "Guesstimation Analysis - Available Commands:"
	@echo ""
	@echo "  make setup     - Initial setup (creates .env, installs dependencies)"
	@echo "  make sync      - Install/update dependencies"
	@echo "  make dev       - Start both frontend and backend in development"
	@echo "  make frontend  - Start only frontend development server"
	@echo "  make server    - Start only backend server"
	@echo "  make build     - Build frontend for production"
	@echo "  make start     - Start production server"
	@echo "  make clean     - Clean up build artifacts and dependencies"
	@echo "  make test      - Test database connection and functionality"
	@echo "  make help      - Show this help message"
	@echo ""
	@echo "Voice command examples:"
	@echo "- 'I want to estimate how many people go to movies in India'"
	@echo "- 'Create markdown from this conversation'"
	@echo "- 'Export my analysis'"
	@echo "- 'Show my previous analyses'"

