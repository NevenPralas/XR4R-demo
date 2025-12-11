#!/usr/bin/env python3
import open3d as o3d
import numpy as np
import sys
import os
import time

def create_mesh_from_pointcloud(ply_file, output_file="mesh_output.ply"):
   """Create mesh from point cloud PLY file"""
   
   if not os.path.exists(ply_file):
       print(f"File {ply_file} does not exist!")
       return False
   
   print(f"Processing {ply_file}...")
   
   try:
       # === 1. Loading point cloud ===
       print("Loading point cloud...")
       pcd = o3d.io.read_point_cloud(ply_file)
       print(f"Loaded {len(pcd.points)} points")
       
       # === 2. Noise removal ===
       print("Removing outliers...")
       pcd, ind = pcd.remove_statistical_outlier(nb_neighbors=75, std_ratio=1.0)
       print(f"Remaining {len(pcd.points)} points after cleaning")
       
       # === 3. (Optional) very light downsample ===
       print("Light downsampling...")
       pcd = pcd.voxel_down_sample(voxel_size=0.01)
       print(f"Remaining {len(pcd.points)} points after downsampling")
       
       # === 4. Normal estimation ===
       print("Estimating normals...")
       pcd.estimate_normals(search_param=o3d.geometry.KDTreeSearchParamHybrid(
           radius=0.1, max_nn=50))
       pcd.orient_normals_consistent_tangent_plane(50)
       print("Normals estimated and oriented")
       
       # === 5. Poisson reconstruction ===
       print("Poisson mesh reconstruction...")
       mesh, densities = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(
           pcd, depth=10)
       print(f"Created mesh with {len(mesh.vertices)} vertices and {len(mesh.triangles)} triangles")

       # === Transfer Point Color to Mesh Color
       if pcd.has_colors():
           print("Transferring vertex colors from point cloud...")
           pcd_tree = o3d.geometry.KDTreeFlann(pcd)
           mesh.vertex_colors = o3d.utility.Vector3dVector([])
           
           for v in mesh.vertices:
               _, idx, _ = pcd_tree.search_knn_vector_3d(v,1)
               mesh.vertex_colors.append(pcd.colors[idx[0]])
           print("Colors transferred!")
       else:
           print("Warning: Input point cloud has no colors!")
           
           
        
       # === 6. Filtering low-density vertices ===
       print("Filtering low-density vertices...")
       densities = np.asarray(densities)
       cutoff = np.quantile(densities, 0.20)
       vertices_to_remove = densities < cutoff
       mesh.remove_vertices_by_mask(vertices_to_remove)
       print(f"Remaining {len(mesh.vertices)} vertices after filtering")
       
       # === 7. Mesh cleanup ===
       print("Cleaning mesh...")
       mesh.remove_unreferenced_vertices()
       mesh.remove_degenerate_triangles()
       mesh.remove_duplicated_triangles()
       mesh.remove_duplicated_vertices()
       mesh.remove_non_manifold_edges()
       print(f"Final mesh: {len(mesh.vertices)} vertices, {len(mesh.triangles)} triangles")
       
       # === 8. Saving results ===
       print(f"Saving mesh to {output_file}...")
       success = o3d.io.write_triangle_mesh(output_file, mesh)
       
       if success:
           print(f"Mesh successfully saved to {output_file}")
           return True
       else:
           print("Error saving mesh!")
           return False
           
   except Exception as e:
       print(f"Error: {e}")
       return False

def main():
   """Main function"""
   
   # Start timer
   start_time = time.time()
   
   # Check command line arguments
   if len(sys.argv) < 2:
       print("Point Cloud to Mesh Converter")
       print("=" * 40)
       print("Missing PLY file argument!")
       print(f"\nUsage: python {sys.argv[0]} <input.ply> [output.ply]")
       print("\nExamples:")
       print(f"  python {sys.argv[0]} snapshot.ply")
       print(f"  python {sys.argv[0]} snapshot.ply custom_mesh.ply")
       
       # Show available PLY files
       ply_files = [f for f in os.listdir('.') if f.endswith('.ply')]
       if ply_files:
           print(f"\nAvailable PLY files in directory:")
           for ply_file in sorted(ply_files):
               print(f"  - {ply_file}")
       
       return
   
   # Get arguments
   input_file = sys.argv[1]
   
   # Output file (optional)
   output_file = "mesh_output.ply"
   if len(sys.argv) >= 3:
       output_file = sys.argv[2]
       if not output_file.endswith('.ply'):
           output_file += '.ply'
   
   # Create mesh
   success = create_mesh_from_pointcloud(input_file, output_file)
   
   # Calculate execution time
   end_time = time.time()
   execution_time = end_time - start_time
   
   if success:
       print(f"\nFINISHED! Mesh has been saved as {output_file}")
   
   # Print execution time
   minutes = int(execution_time // 60)
   seconds = execution_time % 60
   
   if minutes > 0:
       print(f"\nExecution time: {minutes} min {seconds:.2f} sec (total: {execution_time:.2f} sec)")
   else:
       print(f"\nExecution time: {execution_time:.2f} seconds")

if __name__ == "__main__":
   main()