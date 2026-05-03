# MatTech Platform - Frontend Build System

## 📋 Descripción

Este proyecto utiliza **Tailwind CSS CLI** con una arquitectura de **CSS modular** para un sistema de diseño profesional, escalable y mantenible.

## 🎨 Estructura CSS

```
static/css/
├── src/                          # Archivos fuente (editables)
│   ├── input.css                # Punto de entrada principal
│   ├── variables.css            # Variables CSS y design tokens
│   ├── components.css           # Componentes reutilizables
│   └── animations.css           # Animaciones personalizadas
└── dist/
    └── output.css               # CSS compilado (generado automáticamente)
```

## 🚀 Comandos de Build

### Desarrollo (Watch Mode)
Compila CSS automáticamente cuando detecta cambios:
```bash
npm run dev
```

### Build de Producción
Compila y minifica CSS para producción:
```bash
npm run build
```

### Build con Variables de Entorno
```bash
npm run build:prod
```

## 🎯 Características del Sistema

### 1. **Variables CSS (variables.css)**
- Design tokens centralizados
- Colores de marca personalizados
- Escalas de espaciado, tipografía, sombras
- Transiciones y duraciones de animación
- Variables específicas de MatTech

### 2. **Componentes (components.css)**
- **Botones**: `btn`, `btn-primary`, `btn-secondary`, `btn-accent`, `btn-outline`, `btn-ghost`
- **Cards**: `card`, `card-hover`, `card-glass`, `card-gradient`
- **Badges**: `badge-primary`, `badge-success`, `badge-warning`, `badge-error`
- **Inputs**: `input`, `input-error`, `input-with-icon`
- **Navigation**: `nav-link`, `navbar`, `sidebar`
- **Hero Components**: `hero`, `hero-title`, `hero-subtitle`
- **Feature Cards**: `feature-card`, `feature-icon`, `feature-description`
- **Stats**: `stat-card`, `stat-value`, `stat-label`
- **CTA**: `cta-section`, `cta-content`
- **Alerts**: `alert-success`, `alert-warning`, `alert-error`, `alert-info`
- **Modals**: `modal`, `modal-backdrop`, `modal-content`
- **Loading States**: `skeleton`, `spinner`

### 3. **Animaciones (animations.css)**
- `animate-fade-in`, `animate-fade-in-up`, `animate-fade-in-down`
- `animate-fade-in-left`, `animate-fade-in-right`
- `animate-scale-in`, `animate-slide-in-right`, `animate-slide-in-left`
- `animate-float`, `animate-pulse-glow`, `animate-gradient`
- `animate-bounce-gentle`, `animate-rotate-slow`, `animate-shimmer`
- `animate-wave`, `animate-reveal`, `animate-typewriter`
- **Animation Delays**: `animation-delay-100` hasta `animation-delay-1000`
- **Hover Effects**: `hover-lift`, `hover-glow`, `hover-rotate`, `hover-scale`

### 4. **Utilidades Personalizadas**
- `gradient-text`: Texto con gradiente
- `gradient-bg`: Fondo con gradiente suave
- `glassmorphism`: Efecto de vidrio esmerilado
- `bg-grid`: Fondo con cuadrícula
- `bg-dots`: Fondo con puntos

## 🎨 Paleta de Colores

### Primary (Azul)
```css
primary-50 a primary-950 (11 tonos)
```

### Secondary (Púrpura)
```css
secondary-50 a secondary-950 (11 tonos)
```

### Accent (Magenta)
```css
accent-50 a accent-950 (11 tonos)
```

### Colores de Estado
- `success`: #10b981 (Verde)
- `warning`: #f59e0b (Ámbar)
- `error`: #ef4444 (Rojo)

## 📦 Plugins Instalados

- **@tailwindcss/forms**: Estilos mejorados para formularios
- **@tailwindcss/typography**: Estilos tipográficos para contenido
- **@tailwindcss/aspect-ratio**: Utilidades para aspect ratio

## 🔧 Configuración (tailwind.config.js)

### Content
Escanea automáticamente:
- `./templates/**/*.html`
- `./apps/**/templates/**/*.html`
- `./static/js/**/*.js`

### Theme Extensions
- **Colores personalizados**: primary, secondary, accent
- **Fuentes**: Inter (sans/display/body), Fira Code (monospace)
- **Animaciones**: 12+ animaciones personalizadas con keyframes
- **Sombras**: soft, glow, glow-lg, inner-lg
- **Border Radius**: 4xl (2rem), 5xl (2.5rem)
- **Spacing**: 128 (32rem), 144 (36rem)

## 📝 Workflow de Desarrollo

### 1. Iniciar Watch Mode
```bash
npm run dev
```
Esto observará cambios en `static/css/src/**/*.css` y recompilará automáticamente.

### 2. Editar Archivos CSS
- **Variables**: Modificar `variables.css` para cambiar design tokens
- **Componentes**: Agregar/modificar componentes en `components.css`
- **Animaciones**: Crear nuevas animaciones en `animations.css`
- **Base**: Ajustar estilos globales en `input.css`

### 3. Ver Cambios
Los cambios se aplicarán automáticamente. Solo refresca el navegador.

### 4. Build de Producción
Antes de desplegar:
```bash
npm run build
```

## 🏗️ Integración con Django

El CSS compilado se sirve a través de Django static files:
```html
{% load static %}
<link rel="stylesheet" href="{% static 'css/dist/output.css' %}">
```

## 📊 Optimizaciones

### Producción
- **Minificación**: CSS completamente minificado
- **PurgeCSS**: Automáticamente elimina clases no utilizadas
- **Autoprefixer**: Añade prefijos de navegador automáticamente
- **Compresión**: Tamaño de archivo optimizado

### Desarrollo
- **Source Maps**: Para debugging fácil
- **Watch Mode**: Recompilación instantánea
- **Hot Reload**: Integración con Django runserver

## 🎓 Uso de Componentes

### Ejemplo: Botón Primario
```html
<button class="btn btn-primary">
  Comenzar Ahora
</button>
```

### Ejemplo: Card con Hover
```html
<div class="card card-hover">
  <div class="card-body">
    <h3 class="feature-title">Título</h3>
    <p class="feature-description">Descripción...</p>
  </div>
</div>
```

### Ejemplo: Animación
```html
<div class="animate-fade-in-up animation-delay-200">
  <h1>Título Animado</h1>
</div>
```

### Ejemplo: Efecto Glassmorphism
```html
<div class="glassmorphism p-8 rounded-2xl">
  Contenido con efecto de vidrio
</div>
```

## 🔍 Debugging

### Ver CSS Generado
El archivo compilado está en:
```
static/css/dist/output.css
```

### Verificar Clases
Todas las clases de Tailwind + clases personalizadas están disponibles.

### Browser DevTools
Usa las herramientas de desarrollo del navegador para inspeccionar estilos aplicados.

## 📚 Recursos

- [Tailwind CSS Documentation](https://tailwindcss.com/docs)
- [Flowbite Components](https://flowbite.com/)
- [PostCSS Documentation](https://postcss.org/)

## ⚡ Performance

### Tamaños Aproximados
- **Desarrollo**: ~100KB (sin comprimir)
- **Producción**: ~15-30KB (minificado + gzipped)

### Tiempo de Build
- **Primera compilación**: ~700ms
- **Recompilaciones**: ~200-300ms

## 🎯 Próximos Pasos

1. ✅ Sistema de CSS modular implementado
2. ✅ Componentes reutilizables creados
3. ✅ Animaciones personalizadas agregadas
4. ✅ Build process automatizado
5. 🔄 Agregar más componentes según necesidades
6. 🔄 Optimizar animaciones para performance
7. 🔄 Documentar patrones de diseño

---

**MatTech Platform** - Sistema de diseño profesional con Tailwind CSS CLI
