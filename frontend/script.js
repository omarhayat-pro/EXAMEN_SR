// Configuration
const API_BASE_URL = 'http://localhost:5000/api';

// DOM elements
const apiStatusElement = document.getElementById('api-status');
const usersContainer = document.getElementById('users-container');
const productsContainer = document.getElementById('products-container');

// Fonction pour vérifier le statut de l'API
async function checkAPIStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (response.ok) {
            const data = await response.json();
            apiStatusElement.textContent = `API opérationnelle - ${data.status}`;
            apiStatusElement.className = 'status-success';
            return true;
        } else {
            throw new Error('API non disponible');
        }
    } catch (error) {
        apiStatusElement.textContent = 'API hors ligne';
        apiStatusElement.className = 'status-error';
        return false;
    }
}

// Fonction pour récupérer et afficher les utilisateurs
async function loadUsers() {
    try {
        const response = await fetch(`${API_BASE_URL}/users`);
        if (!response.ok) throw new Error('Erreur lors du chargement des utilisateurs');
        
        const users = await response.json();
        displayUsers(users);
    } catch (error) {
        usersContainer.innerHTML = `<p class="error">Erreur: ${error.message}</p>`;
    }
}

// Fonction pour afficher les utilisateurs
function displayUsers(users) {
    if (users.length === 0) {
        usersContainer.innerHTML = '<p>Aucun utilisateur trouvé.</p>';
        return;
    }
    
    usersContainer.innerHTML = users.map(user => `
        <div class="user-card">
            <h3>${user.username}</h3>
            <p>Email: ${user.email}</p>
            <p>Créé le: ${new Date(user.created_at).toLocaleDateString('fr-FR')}</p>
        </div>
    `).join('');
}

// Fonction pour récupérer et afficher les produits
async function loadProducts() {
    try {
        const response = await fetch(`${API_BASE_URL}/products`);
        if (!response.ok) throw new Error('Erreur lors du chargement des produits');
        
        const products = await response.json();
        displayProducts(products);
    } catch (error) {
        productsContainer.innerHTML = `<p class="error">Erreur: ${error.message}</p>`;
    }
}

// Fonction pour afficher les produits
function displayProducts(products) {
    if (products.length === 0) {
        productsContainer.innerHTML = '<p>Aucun produit trouvé.</p>';
        return;
    }
    
    productsContainer.innerHTML = products.map(product => `
        <div class="product-card">
            <h3>${product.name}</h3>
            <p>${product.description || 'Pas de description'}</p>
            <p class="price">Prix: ${product.price.toFixed(2)} €</p>
            <p class="stock">Stock: ${product.stock} unités</p>
            <p>Créé le: ${new Date(product.created_at).toLocaleDateString('fr-FR')}</p>
        </div>
    `).join('');
}

// Fonction pour créer des données de test
async function createTestData() {
    try {
        // Créer un utilisateur de test
        await fetch(`${API_BASE_URL}/users`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                username: 'demo_user',
                email: 'demo@example.com'
            })
        });
        
        // Créer un produit de test
        await fetch(`${API_BASE_URL}/products`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                name: 'Produit de démonstration',
                description: 'Ceci est un produit de démonstration',
                price: 29.99,
                stock: 100
            })
        });
    } catch (error) {
        console.log('Erreur lors de la création des données de test:', error);
    }
}

// Fonction principale d'initialisation
async function init() {
    // Vérifier le statut de l'API
    const apiIsReady = await checkAPIStatus();
    
    if (apiIsReady) {
        // Créer des données de test si l'API est prête
        await createTestData();
        
        // Charger les données
        await Promise.all([
            loadUsers(),
            loadProducts()
        ]);
    }
}

// Charger les données quand la page est prête
document.addEventListener('DOMContentLoaded', init);

// Recharger les données toutes les 30 secondes
setInterval(() => {
    if (apiStatusElement.classList.contains('status-success')) {
        loadUsers();
        loadProducts();
    }
}, 30000);