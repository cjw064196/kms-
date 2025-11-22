import { create } from 'zustand';
import type { Document, SearchParams, PaginationParams } from '@/types';

interface DocumentState {
  // 文档列表
  documents: Document[];
  myDocuments: Document[];
  favorites: Document[];

  // 当前文档
  currentDocument: Document | null;

  // 搜索和分页
  searchParams: SearchParams;
  pagination: PaginationParams & { total: number };

  // 加载状态
  isLoading: boolean;
  isSearching: boolean;
  isUploading: boolean;

  // Actions
  setDocuments: (documents: Document[]) => void;
  setMyDocuments: (documents: Document[]) => void;
  setFavorites: (documents: Document[]) => void;
  setCurrentDocument: (document: Document | null) => void;
  setSearchParams: (params: Partial<SearchParams>) => void;
  setPagination: (pagination: Partial<PaginationParams & { total: number }>) => void;
  setLoading: (loading: boolean) => void;
  setSearching: (searching: boolean) => void;
  setUploading: (uploading: boolean) => void;
  addDocument: (document: Document) => void;
  updateDocument: (id: number, updates: Partial<Document>) => void;
  removeDocument: (id: number) => void;
  toggleFavorite: (documentId: number, isFavorited: boolean) => void;
  reset: () => void;
}

const initialState = {
  documents: [],
  myDocuments: [],
  favorites: [],
  currentDocument: null,
  searchParams: {},
  pagination: { page: 1, size: 20, total: 0 },
  isLoading: false,
  isSearching: false,
  isUploading: false,
};

export const useDocumentStore = create<DocumentState>((set, get) => ({
  ...initialState,

  setDocuments: (documents) => set({ documents }),

  setMyDocuments: (myDocuments) => set({ myDocuments }),

  setFavorites: (favorites) => set({ favorites }),

  setCurrentDocument: (currentDocument) => set({ currentDocument }),

  setSearchParams: (params) =>
    set((state) => ({
      searchParams: { ...state.searchParams, ...params }
    })),

  setPagination: (pagination) =>
    set((state) => ({
      pagination: { ...state.pagination, ...pagination }
    })),

  setLoading: (isLoading) => set({ isLoading }),

  setSearching: (isSearching) => set({ isSearching }),

  setUploading: (isUploading) => set({ isUploading }),

  addDocument: (document) =>
    set((state) => ({
      documents: [document, ...state.documents],
      myDocuments: document.uploader_id === get().currentDocument?.uploader_id
        ? [document, ...state.myDocuments]
        : state.myDocuments
    })),

  updateDocument: (id, updates) =>
    set((state) => ({
      documents: state.documents.map(doc =>
        doc.id === id ? { ...doc, ...updates } : doc
      ),
      myDocuments: state.myDocuments.map(doc =>
        doc.id === id ? { ...doc, ...updates } : doc
      ),
      favorites: state.favorites.map(doc =>
        doc.id === id ? { ...doc, ...updates } : doc
      ),
      currentDocument: state.currentDocument?.id === id
        ? { ...state.currentDocument, ...updates }
        : state.currentDocument
    })),

  removeDocument: (id) =>
    set((state) => ({
      documents: state.documents.filter(doc => doc.id !== id),
      myDocuments: state.myDocuments.filter(doc => doc.id !== id),
      favorites: state.favorites.filter(doc => doc.id !== id),
      currentDocument: state.currentDocument?.id === id ? null : state.currentDocument
    })),

  toggleFavorite: (documentId, isFavorited) =>
    set((state) => {
      const updateDoc = (doc: Document) =>
        doc.id === documentId ? { ...doc, is_favorited: isFavorited } : doc;

      return {
        documents: state.documents.map(updateDoc),
        myDocuments: state.myDocuments.map(updateDoc),
        favorites: isFavorited
          ? state.favorites
          : state.favorites.filter(doc => doc.id !== documentId),
        currentDocument: state.currentDocument?.id === documentId
          ? { ...state.currentDocument, is_favorited: isFavorited }
          : state.currentDocument
      };
    }),

  reset: () => set(initialState),
}));